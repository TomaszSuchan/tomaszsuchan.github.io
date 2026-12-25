# tomaszsuchan.github.io

Plain Jekyll site. GitHub Pages builds it on every push, nothing to install.

| To change | Edit |
|---|---|
| News | add `_posts/YYYY-MM-DD-short-name.md` (copy an existing one; `image: file.jpg` and `image_alt:` are optional) |
| Papers | `_data/publications.yml`, `publications_local.yml`, `books.yml`, `conferences.yml` |
| Media coverage, listed by paper DOI | `_data/outreach.yml` |
| Software, protocols, datasets | `_data/resources.yml` |
| Projects: aims, funding, papers (by DOI) | `_data/projects.yml` |
| Research themes | `_data/themes.yml` |
| CV, home page text | `cv.html`, `index.html` |
| Menu, email, profiles, social accounts | `_config.yml` |

## Pictures

Put files with these names in `assets/images/` and they replace the empty frames:

- `hero.jpg`: wide banner, 3:1, about 2000 px
- `portrait.jpg`: square, about 600 px
- `theme-relicts.jpg`, `theme-ancient-dna.jpg`, `theme-migration.jpg`, `theme-divides.jpg`, `theme-amphibians.jpg`, `theme-methods.jpg`, `theme-conservation.jpg`: 3:2, about 1000 px

## Local preview (optional)

    bundle install
    bundle exec jekyll serve

## Fieldwork map

The map on the CV page is drawn from iNaturalist observations by `scripts/fieldwork_map.py`.
GitHub runs it on the 3rd of every month and commits the new map if it changed.
To update it now: Actions > Fieldwork map > Run workflow, or run `python3 scripts/fieldwork_map.py` and commit.
`MERGE_KM` and `RADIUS` at the top of the script set how coarse the map is.
