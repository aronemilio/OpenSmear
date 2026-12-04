package main

import (
	"embed"
	"html/template"
	"log"
	"net/http"
	"os"
)

//go:embed web/templates/index.html web/static/*
var assets embed.FS

func main() {
	page := template.Must(template.ParseFS(assets, "web/templates/index.html"))
	mux := http.NewServeMux()
	mux.Handle("/static/", http.FileServer(http.FS(assets)))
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
