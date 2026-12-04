.PHONY: build build-arm64 test verify clean

build:
	go build -ldflags="-s -w" -o opensmear ./cmd/opensmear

build-arm64:
	mkdir -p dist
	GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build -ldflags="-s -w" -o dist/opensmear-linux-arm64 ./cmd/opensmear

test:
	go test ./...
	.venv/bin/pytest -q

verify:
	go vet ./...
	bash ~/.gemini/skills/verify/scripts/verify.sh

clean:
	rm -rf dist opensmear
