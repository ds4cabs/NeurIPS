# NeurIPS 2026 Biomedical Paper Explorer

A dependency-free, searchable directory of **711 NeurIPS 2026 papers** related to AI for science, neuroscience, biomedicine, and drug discovery.

## Features

- Full-text search across titles, institutions, and research areas
- Filters for area, institution, and selection method
- Sort by title, institution, or research area
- Direct links to official NeurIPS poster/oral pages
- Responsive, accessible static page that works without a build step

## Preview locally

You can open `index.html` directly, or serve the repository locally from PowerShell:

```powershell
cd C:\Users\Shich\Github\NeurIPS
python -m http.server 8000
```

Open <http://localhost:8000>. Stop the server with `Ctrl+C`.

## Rebuild the data

The generated dataset is `data/papers.js`. To rebuild it from the pinned upstream snapshot:

```powershell
cd C:\Users\Shich\Github\NeurIPS
python scripts\build_data.py
```

The build script pins Jueun Kim's explorer commit and verifies that exactly 711 unique papers are generated.

## Test

```powershell
cd C:\Users\Shich\Github\NeurIPS
python -m unittest discover -s tests -v
```

## Data provenance

- Source: [Jueun Kim's NeurIPS 2026 Explorer](https://github.com/juevn/neurips2026)
- Program snapshot: 2026-10-17
- Selection: 638 papers assigned to the source's inferred **AI for Science & Neuro** area, plus 73 supplied biomedical-title matches from other areas
- Research areas are inferred clusters, not official NeurIPS tags
- This independent directory is not affiliated with or endorsed by NeurIPS
