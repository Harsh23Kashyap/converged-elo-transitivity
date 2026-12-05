# website

Static Vite site. `npm ci`, then `npm run build` (projects `results/` into `public/data.json`, writes `dist/`) and `npm run check` (compares every projected field back to the results). `SITE_BASE` sets the base path (default `./`). `build/` holds the projection scripts; `tools/check_export.py` checks an exported resample record.
