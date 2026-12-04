package main

import (
	"bytes"
	"encoding/json"
	"image"
	"image/color"
	"image/png"
	"mime/multipart"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestRouterIndexAndAnalyze(t *testing.T) {
	srv := newRouter()

	req := httptest.NewRequest(http.MethodGet, "/", nil)
	rec := httptest.NewRecorder()
	srv.ServeHTTP(rec, req)
	if rec.Code != http.StatusOK {
		t.Fatalf("expected 200 on /, got %d", rec.Code)
	}

	img := image.NewRGBA(image.Rect(0, 0, 32, 32))
	for y := 0; y < 32; y++ {
		for x := 0; x < 32; x++ {
			c := color.RGBA{R: 225, G: 215, B: 225, A: 255}
			if x >= 8 && x <= 14 && y >= 8 && y <= 14 {
				c = color.RGBA{R: 70, G: 40, B: 95, A: 255}
			}
			img.Set(x, y, c)
		}
	}
	var body bytes.Buffer
	mw := multipart.NewWriter(&body)
	fw, err := mw.CreateFormFile("image", "sample.png")
	if err != nil {
		t.Fatal(err)
	}
	if err := png.Encode(fw, img); err != nil {
		t.Fatal(err)
	}
	_ = mw.Close()

	req2 := httptest.NewRequest(http.MethodPost, "/api/analyze", &body)
	req2.Header.Set("Content-Type", mw.FormDataContentType())
	rec2 := httptest.NewRecorder()
	srv.ServeHTTP(rec2, req2)
	if rec2.Code != http.StatusOK {
		t.Fatalf("expected 200 on /api/analyze, got %d: %s", rec2.Code, rec2.Body.String())
	}

	var parsed analyzeResponse
	if err := json.Unmarshal(rec2.Body.Bytes(), &parsed); err != nil {
		t.Fatal(err)
	}
	if parsed.Quality.Width != 32 || parsed.Quality.Height != 32 {
		t.Fatalf("unexpected dimensions: %+v", parsed.Quality)
	}
	if parsed.Quality.CellCandidates != 1 {
		t.Fatalf("expected 1 cell candidate, got %d", parsed.Quality.CellCandidates)
	}
}
