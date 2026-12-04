package main

import (
	"html/template"
	"log"
	"net/http"
	"os"

	"opensmear/web"
)

func main() {
	page := template.Must(template.ParseFS(web.Assets, "templates/index.html"))
	mux := http.NewServeMux()
	mux.Handle("/static/", http.FileServer(http.FS(web.Assets)))
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" { http.NotFound(w, r); return }
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		if err := page.ExecuteTemplate(w, "index.html", nil); err != nil { http.Error(w, "No se pudo renderizar la página", http.StatusInternalServerError) }
	})
	addr := ":8080"
	if p := os.Getenv("PORT"); p != "" { addr = ":" + p }
	log.Printf("OpenSmear disponible en http://localhost%s", addr)
	log.Fatal(http.ListenAndServe(addr, mux))
}
