PDF := build/template.pdf
LOG := build/template.log

.PHONY: pdf profile clean

pdf:
	mkdir -p build
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build template.tex

profile: pdf
	@{ \
		echo "Universal Beamer Template profile"; \
		pdfinfo "$(PDF)" | sed -n -E '/^(Pages|Page size|File size|PDF version):/p'; \
		echo; echo "Fonts:"; \
		pdffonts "$(PDF)" | sed -n '1,14p'; \
	} > build/profile.txt
	@cat build/profile.txt

clean:
	latexmk -C -outdir=build template.tex >/dev/null 2>&1 || true
	rm -f build/template.pdf build/template.log build/profile.txt

