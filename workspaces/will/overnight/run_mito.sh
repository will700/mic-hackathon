#!/bin/bash
# MitoEM outside test, after t1-mito: tables, post-pass, assemble into design_mito/, designs, then compare and d8 with the judge's recipe unchanged.
set -u; cd "$(dirname "$0")"
uv run build_tables.py 6 mito > design/out/mito_build.log 2>&1
uv run post.py 6 > design/out/mito_post.log 2>&1
OUTSIDE=mito uv run assemble.py > design/out/mito_assemble.log 2>&1
DESIGN_DIR=design_mito uv run designs.py > design/out/mito_designs.log 2>&1
cd design && DESIGN_DIR=../design_mito uv run compare.py > out/compare_mito.md 2>/dev/null
uv run d8.py ../design_mito > out/d8_mito.md 2>/dev/null
echo MITO DONE
