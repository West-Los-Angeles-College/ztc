# WLAC ZTC Pathway Discovery 2.0 — development prototype

Deploy to a separate `pathways-v2/` directory in the existing GitHub Pages repository. Keep the original intact. Locally run `python -m http.server 8000` in this folder, then open http://localhost:8000. No backend or credentials required. JSON import works locally too.

## Data
Replace pathways.json with approved data. Supports the prior flat `requirements` model and new `groups` (name, choose, courses). Each course needs course, units, sections; optional title, semester, prerequisites (array). Sections need term, section (string), ztc (true/false/null); optional link, modality (Online/In person/Hybrid), timeBand (Day/Evening). Program fields: name, type, description, catalogYear, reviewed. Dataset fields: sample, asOf, programs. Keep sample=true for demonstrations. Only use sample=false for genuine records; true ZTC flags require authoritative section-level evidence. Join schedule and textbook data by term plus section, never infer ZTC from missing links.

## Limitations and launch gates
This is a replacement development prototype based on the earlier documented design, not a patch to the current repository. No verified catalog or schedule data included. Group coverage is a screening metric, not a degree audit; it does not resolve overlapping groups, unit minimums, prerequisites, Cal-GETC or transfer rules. Semester planning is manual. Spanish translation, live imports, official savings methodology and full WCAG 2.2 AA audit remain pending. Browser storage is local; imported data does not persist across reloads unless deployed as pathways.json. Existing saved plans do not migrate. Revalidate saved section choices after schedule updates. Obtain institutional and counselor review before publishing.
