PYTHON := python3
UV := uv

.PHONY: all slides-pdf full media pptx appendix present test-presenter qa basic-qa stage1 clean

# Default: Build complete 262-page PhD defense deliverables (PDF + 1.3x/1x/1.5x/2.5x Audio + 1080p Video + 4K PPTX with Speaker Notes)
all: slides-pdf media pptx

# Build PDF + Conversational 1.3x Transcript + Appendix Transcript + .pdfpc + Quality Audit (NO audio, video, or PPTX)
slides-pdf:
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/overhaul_figs/build_sec1_5_opening_syn.py
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/overhaul_figs/build_sec2_gpusim_partA.py
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/overhaul_figs/build_sec2_gpusim_partB.py
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/overhaul_figs/build_sec3_tabrd.py
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/overhaul_figs/build_sec4_vitabeta.py
	$(PYTHON) scripts/overhaul_figs/generate_beamer_tex.py
	cd slides && TEXINPUTS=".:$(CURDIR)/slides:$(CURDIR)/..:" latexmk -pdf -interaction=nonstopmode -halt-on-error final_defense_deck.tex
	cp slides/final_defense_deck.pdf final_defense_slides.pdf
	$(PYTHON) scripts/update_polished_transcript.py
	$(PYTHON) scripts/assemble_appendix_transcript.py
	$(PYTHON) scripts/export_pdfpc_notes.py
	$(PYTHON) scripts/rebuild_main_media.py --lint-only
	$(PYTHON) scripts/audit_appendix_quality.py

full:
	$(PYTHON) scripts/build_merged_defense.py

media:
	$(UV) run --with "edge-tts>=7.2.0" $(PYTHON) scripts/rebuild_main_media.py

pptx:
	$(UV) run --with python-pptx --with pillow $(PYTHON) scripts/build_pptx_with_notes.py

appendix:
	$(UV) run --with matplotlib --with numpy $(PYTHON) scripts/build_appendix_figures.py
	cd slides && TEXINPUTS=".:$(CURDIR)/slides:$(CURDIR)/..:" latexmk -g -pdf -interaction=nonstopmode -halt-on-error final_defense_deck.tex
	cp slides/final_defense_deck.pdf final_defense_slides.pdf
	$(PYTHON) scripts/assemble_appendix_transcript.py
	$(PYTHON) scripts/export_pdfpc_notes.py
	$(PYTHON) scripts/audit_appendix_quality.py

present:
	./present_defense.sh

test-presenter:
	$(PYTHON) beamer_presenter/test_presenter.py

qa:
	$(UV) run --with "edge-tts>=7.2.0" $(PYTHON) qa_defense/scripts/synthesize_qa_audio.py
	$(UV) run --with python-pptx --with pillow $(PYTHON) qa_defense/scripts/build_qa_pptx.py

basic-qa:
	$(UV) run --with "edge-tts>=7.2.0" $(PYTHON) qa_defense/scripts/synthesize_basic_qa_audio.py

stage1:
	$(PYTHON) scripts/build_merged_defense.py --stage1-only

clean:
	rm -f slides/*.aux slides/*.log slides/*.nav slides/*.out slides/*.snm slides/*.toc slides/*.fls slides/*.fdb_latexmk
