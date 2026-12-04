package main

import (
	"encoding/json"
	"html/template"
	"image"
	_ "image/gif"
	_ "image/jpeg"
	_ "image/png"
	"log"
	"math"
	"net/http"
	"os"
	"time"

	"opensmear/web"
)

const maxUploadBytes = 16 << 20 // 16 MiB

type qualityMetrics struct {
	Width          int     `json:"width"`
	Height         int     `json:"height"`
	Brightness     float64 `json:"brightness"`
	Contrast       float64 `json:"contrast"`
	Sharpness      float64 `json:"sharpness"`
	CellCandidates int     `json:"cell_candidates"`
}

type analyzeResponse struct {
	Status         string         `json:"status"`
	ModelConnected bool           `json:"model_connected"`
	Format         string         `json:"format"`
	Quality        qualityMetrics `json:"quality"`
	Warnings       []string       `json:"warnings"`
	LatencyMs      float64        `json:"latency_ms"`
}

func computeQuality(img image.Image) qualityMetrics {
	b := img.Bounds()
	w, h := b.Dx(), b.Dy()
	stepX := max(1, w/256)
	stepY := max(1, h/256)

	var sum, sumSq, gradSum float64
	var count, gradCount int
	var prevRow []float64
	cols := (w + stepX - 1) / stepX
	rows := (h + stepY - 1) / stepY
	grid := make([]float64, rows*cols)
	currRow := make([]float64, cols)

	for y, yi := b.Min.Y, 0; y < b.Max.Y; y, yi = y+stepY, yi+1 {
		for x, xi := b.Min.X, 0; x < b.Max.X; x, xi = x+stepX, xi+1 {
			r, g, bl, _ := img.At(x, y).RGBA()
			lum := (0.299*float64(r) + 0.587*float64(g) + 0.114*float64(bl)) / 257.0
			currRow[xi] = lum
			grid[yi*cols+xi] = lum
			sum += lum
			sumSq += lum * lum
			count++
			if xi > 0 {
				gradSum += math.Abs(lum - currRow[xi-1])
				gradCount++
			}
			if prevRow != nil {
				gradSum += math.Abs(lum - prevRow[xi])
				gradCount++
			}
		}
		if prevRow == nil {
			prevRow = make([]float64, cols)
		}
		copy(prevRow, currRow)
	}

	mean := sum / float64(max(1, count))
	variance := max(0.0, sumSq/float64(max(1, count))-mean*mean)
	stddev := math.Sqrt(variance)
	sharpness := 0.0
	if gradCount > 0 {
		sharpness = gradSum / float64(gradCount)
	}
	return qualityMetrics{
		Width:          w,
		Height:         h,
		Brightness:     math.Round(mean*10) / 10,
		Contrast:       math.Round(stddev*10) / 10,
		Sharpness:      math.Round(sharpness*10) / 10,
		CellCandidates: countDarkRegions(grid, rows, cols, mean-max(12.0, 0.75*stddev)),
	}
}

// countDarkRegions estima regiones celulares teñidas mediante umbralización y componentes conectados 4-vecinos.
func countDarkRegions(grid []float64, rows, cols int, threshold float64) int {
	visited := make([]bool, len(grid))
	stack := make([]int, 0, 64)
	regions := 0
	for i, lum := range grid {
		if visited[i] || lum >= threshold {
			continue
		}
		visited[i] = true
		stack = append(stack[:0], i)
		area := 0
		for len(stack) > 0 {
			cur := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			area++
			r, c := cur/cols, cur%cols
			for _, nb := range [4]int{cur - cols, cur + cols, cur - 1, cur + 1} {
				nr, nc := nb/cols, nb%cols
				if nb < 0 || nb >= len(grid) || (nr != r && nc != c) || visited[nb] || grid[nb] >= threshold {
					continue
				}
				visited[nb] = true
				stack = append(stack, nb)
			}
		}
		if area >= 4 {
			regions++
		}
	}
	return regions
}

func handleAnalyze(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}
	start := time.Now()
	r.Body = http.MaxBytesReader(w, r.Body, maxUploadBytes)
	file, _, err := r.FormFile("image")
	if err != nil {
		http.Error(w, "Missing 'image' field or upload exceeds 16 MiB", http.StatusBadRequest)
		return
	}
	defer file.Close()

	img, format, err := image.Decode(file)
	if err != nil {
		http.Error(w, "Unsupported image format (use PNG, JPG, or GIF)", http.StatusUnsupportedMediaType)
		return
	}

	q := computeQuality(img)
	warnings := []string{}
	if q.Brightness < 45 {
		warnings = append(warnings, "Underexposed image (too dark)")
	} else if q.Brightness > 225 {
		warnings = append(warnings, "Overexposed image (too bright)")
	}
	if q.Sharpness < 4.5 {
		warnings = append(warnings, "Possible blur: check microscope focus")
	}

	resp := analyzeResponse{
		Status:         "exploratory_only",
		ModelConnected: false,
		Format:         format,
		Quality:        q,
		Warnings:       warnings,
		LatencyMs:      math.Round(float64(time.Since(start).Microseconds())/100.0) / 10.0,
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(resp)
}

func newRouter() http.Handler {
	page := template.Must(template.ParseFS(web.Assets, "templates/index.html"))
	mux := http.NewServeMux()
	mux.Handle("/static/", http.FileServer(http.FS(web.Assets)))
	mux.HandleFunc("/api/analyze", handleAnalyze)
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		if err := page.ExecuteTemplate(w, "index.html", nil); err != nil {
			http.Error(w, "Could not render the page", http.StatusInternalServerError)
		}
	})
	return mux
}

func main() {
	addr := ":8080"
	if p := os.Getenv("PORT"); p != "" {
		addr = ":" + p
	}
	log.Printf("OpenSmear disponible en http://localhost%s", addr)
	log.Fatal(http.ListenAndServe(addr, newRouter()))
}
