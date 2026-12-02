# ADR 0002: enclosures generated in Python with manifold3d

**Status:** accepted · **Date:** 2026-12-02

## Context
Four boards with different outlines, connectors and buttons, more to come. Hand-modelling each
enclosure in CAD doesn't scale, and every fix (clearance, snap strength) would have to be repeated.

## Decision
A parametric generator in Python on top of [manifold3d](https://github.com/elalish/manifold) (robust
CSG, guaranteed manifold output). Board data comes from the manufacturers' production files (Gerber,
drill, pick-and-place), not from measurements. Output: STL per part and a ready 3MF plate for the
Bambu Lab A1.

## Consequences
- A fix in `enclosure.py` applies to every board; `verify.py` in CI catches collisions and broken meshes.
- Changes are reviewable as code diffs; the STL diffs are only a by-product.
- No GUI CAD round trip. Visual checks go through `render.py` and `overlay.py`.
