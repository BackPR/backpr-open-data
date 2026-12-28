# BackPR open data for US youth programs

[![CI](https://github.com/BackPR/backpr-open-data/actions/workflows/ci.yml/badge.svg)](https://github.com/BackPR/backpr-open-data/actions/workflows/ci.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23577823.svg)](https://doi.org/10.5281/zenodo.23577823)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Reference data on camps, after-school programs, childcare and youth sports in the United States, compiled by [BackPR](https://backpr.com), a company that makes registration and payments software for youth programs. Each dataset names its sources, and the data is free to use under CC BY 4.0. The repository also has an open-source (MIT) Python library, command line and MCP server for asking questions of the data.

- **State rules** for all 50 states and DC: childcare licensing, staff ratios, camp licensing, background checks, medication and mandated child abuse reporting, with links to the official sources
- **A registration software pricing index:** what 56 platforms publish about price, fees and nonprofit terms
- **Youth and community nonprofits by state**, counted from IRS records
- **Child care costs** by state and county, from the U.S. Department of Labor, and **licensed child care seats** for the states that publish them
- **An index of free templates for youth program forms**, written by BackPR
- **Counts of the licensed programs listed in BackPR's program finder**, by state, from state and local licensing data

BackPR competes with the companies in the pricing index, so we left BackPR out of it.

The latest versions are listed at **[backpr.com/ai](https://backpr.com/ai)**. This repository is updated from backpr.com every Monday, and each dataset below shows its version and the date we last checked it.

## Quick start

With [uv](https://docs.astral.sh/uv/) installed, ask a question from the command line. Nothing to set up, and the data comes with it:

```bash
uvx --from git+https://github.com/BackPR/backpr-open-data backpr-data staff TX school_age 60
```

```text
Texas, 60 children (school_age): 3 staff, at 1 adult per 26 children
Rule: 26 TAC §746.1601 (ratios) and §746.1609 (maximum group size); ...
Source: https://backpr.com/resources/states/texas#ratios (checked December 2026)
```

Other commands: `rules TX camps`, `compare 4_year_olds TX CA NY`, `cost TX Travis` and `datasets`. Add `--json` before the command for JSON.

From Python (3.10 or newer, no dependencies):

```bash
pip install git+https://github.com/BackPR/backpr-open-data
```

```python
import backpr_open_data as bod

bod.staff_needed("Texas", "school_age", 60)["staff_needed"]   # 3
bod.states_where(camp_license="no")                           # states with no statewide camp license
bod.child_care_cost("TX", "Travis")["weekly_prices"]
```

Where a state's ratio isn't confirmed, the answer is `None`, never a guess.

You can also connect [an AI assistant](#ask-an-ai-assistant-about-this-data), including one that works offline.

**Who it's for:** people building licensing, scheduling or budgeting tools for child care and camps, researchers and journalists comparing states, and program directors who need a rule and its source.

## Use the files

CSV and JSON files are in [`data/`](data/). [`data/datapackage.json`](data/datapackage.json) is a machine-readable index of the files, with each one's version, date, sources, license and citation (in the Frictionless Data Package format).

Load a file straight from this repository, for example with pandas:

```python
import pandas as pd

base = "https://raw.githubusercontent.com/BackPR/backpr-open-data/main/data"
rules = pd.read_csv(f"{base}/state-rules.csv")
nonprofits = pd.read_csv(f"{base}/youth-nonprofits-by-state.csv")
```

Each dataset below also has a live copy on backpr.com, which is updated first.

The same files are also on:

- [Zenodo](https://doi.org/10.5281/zenodo.23577823): a permanent, citable copy with a DOI, for research and reports
- [Hugging Face](https://huggingface.co/datasets/backpr/us-youth-program-data): load it with the datasets library or browse it in the dataset viewer
- [Kaggle](https://www.kaggle.com/datasets/backpr/us-youth-program-data-rules-nonprofits-pricing): explore it in a notebook

## Datasets

Each dataset lists its sources, with notes on how it was made and what it doesn't cover.

<!-- datasets:start -->
### Youth program rules by state: childcare licensing, staff ratios, camps, background checks, medication and mandated reporting

Rules for childcare centers, camps and after-school programs in all 50 states and DC, summarized from official state sources and published copies of state law, with links to each source.

- Files: [`data/state-rules.csv`](data/state-rules.csv), [`data/state-rules.json`](data/state-rules.json) (51 records)
- Version 2026.12 · Last checked December 2026
- Sources: State licensing rules, statutes and agency pages, and published copies of state law such as Cornell's Legal Information Institute, listed per record
- Notes: General information, not legal advice. Rules change; confirm with the state agency. A blank (null) field means the rules set no value or more than one, or we couldn't confirm it from the sources.
- Live copy: https://backpr.com/data/state-rules.json · Page on backpr.com: https://backpr.com/resources/states
- Cite as: BackPR (2026). Youth program rules by state: childcare licensing, staff ratios, camps, background checks, medication and mandated reporting (version 2026.12, checked December 2026). https://backpr.com/data/state-rules.json. CC BY 4.0.

### Registration software pricing index: what 56 platforms publish about price, fees and nonprofit terms

What registration, camp, childcare, class, sports, form, fundraising, event and membership software companies publish about plan prices, nonprofit offers, fees passed on to families, card processing rates, contracts, onboarding fees and Spanish-language support. Each record has a short summary of what the platform publishes, a link to the source and the date we checked.

- Files: [`data/registration-software-pricing-index.csv`](data/registration-software-pricing-index.csv), [`data/registration-software-pricing-index.json`](data/registration-software-pricing-index.json) (56 records)
- Version 1.1 · Last checked December 2026
- Sources: Each company's public pricing pages and terms, linked from its BackPR comparison page
- Notes: BackPR competes with the companies in this index, so we left BackPR out. A value of "not published" means we found nothing, not that the company doesn't offer it. Despite the name, the "published_wording" columns are BackPR's short summaries, not always the company's exact words. Check the linked source before you quote a company. The checked_on date is per company: some were checked again after October 2026, so their entries can differ from BackPR's reports, which use the October 2026 version of this index. CC BY 4.0 covers BackPR's compilation; quoted company text remains the company's. Companies in the index can send corrections to support@backpr.com. BackPR's State of Youth Programs 2026 report uses only the 48 registration and management platforms in this index and leaves out the form, fundraising, event and membership tools (categories "forms" and "membership").
- Live copy: https://backpr.com/data/registration-software-pricing-index.json · Page on backpr.com: https://backpr.com/resources/registration-software-pricing
- Cite as: BackPR (2026). Registration software pricing index: what 56 platforms publish about price, fees and nonprofit terms (version 1.1, checked October to December 2026). https://backpr.com/data/registration-software-pricing-index.json. CC BY 4.0.

### Youth and community nonprofits by state: active 501(c)(3) organizations from IRS data

Counts of active 501(c)(3) youth development, amateur sports, PTA and PTO, recreation, camp and club, children's and youth services, arts education and childcare nonprofits in each state and DC, by group, including how many report under $50,000 in annual revenue or have no revenue amount on file. There are 171,592 nationally. The state rows total 171,286; the other 306 have no state on file or are in US territories, at military addresses or abroad.

- Files: [`data/youth-nonprofits-by-state.csv`](data/youth-nonprofits-by-state.csv), [`data/youth-nonprofits-by-state.json`](data/youth-nonprofits-by-state.json) (51 records)
- Version 1.0 · Last checked September 8, 2026
- Sources: IRS Exempt Organizations Business Master File, posted September 8, 2026
- Notes: Filter: Active 501(c)(3) organizations in the NTEE codes listed for each group. Group codes (NTEE, the IRS's activity codes for nonprofits): Amateur sports: N40, N6x, N7x; Youth development: all O codes; PTAs and PTOs: B94; Recreation, camps and clubs: N20, N30, N31, N50; Children's and youth services: P30; Arts education: A25; Childcare: P33. Each organization is counted once, by its main NTEE code. Some groups, such as amateur sports and arts education, include organizations that also serve adults. The under-$50,000 count (column "under_50k") includes organizations that report annual revenue under $50,000 on their latest IRS filing or have no revenue amount on file.
- Live copy: https://backpr.com/data/youth-nonprofits-by-state.json · Page on backpr.com: https://backpr.com/resources/nonprofits-by-state
- Cite as: BackPR (2026). Youth and community nonprofits by state: active 501(c)(3) organizations from IRS data (version 1.0, checked September 2026). https://backpr.com/data/youth-nonprofits-by-state.json. CC BY 4.0.

### Free youth program form templates: registration, medical, pickup, waivers, policies and staff forms

BackPR's free printable PDF and editable Word templates for camps, after-school programs, childcare and other youth programs, with Spanish versions of the forms families fill out.

- Files: [`data/templates.csv`](data/templates.csv), [`data/templates.json`](data/templates.json) (59 records)
- Version 1.0 · Last checked October 2026
- Sources: Written by BackPR
- Notes: A list of BackPR's free templates, with links to each PDF and Word file. The templates are free to use and change, without credit. They're starting points to adapt, not legal advice. Have a lawyer review waivers and agreements.
- Live copy: https://backpr.com/data/templates.json · Page on backpr.com: https://backpr.com/resources/templates
- Cite as: BackPR (2026). Free youth program form templates: registration, medical, pickup, waivers, policies and staff forms (version 1.0, checked October 2026). https://backpr.com/data/templates.json. CC BY 4.0.

### Licensed childcare capacity by state: seats per 100 children

Licensed seats and programs in 21 states and DC, from their public childcare licensing data, compared with the number of children ages 0 to 12, plus staff-to-child ratios.

- Files: [`data/child-care-capacity-by-state.csv`](data/child-care-capacity-by-state.csv), [`data/child-care-capacity-by-state.json`](data/child-care-capacity-by-state.json) (22 records)
- Version 2026.11.1 · Last checked November 8, 2026
- Sources: Each state's official child care licensing data, as listed per record; U.S. Census Bureau, Vintage 2024 population estimates by age (civilian), July 1, 2024
- Notes: Seats are the licensed capacity each state publishes for licensed childcare centers and school-age programs in its open data. Home-based family childcare isn't included. Capacity is the most children a program may care for at once, not enrollment or open spots. Child counts cover ages 0 to 12 and come from U.S. Census Bureau estimates for July 1, 2024. Seat counts are from November 8, 2026. If fewer than 95% of a state's listings give a capacity, the seat count we show is only a minimum, and the state is left out of per-child figures, totals and scores. States that don't publish a statewide list with capacity have no per-child figure. Michigan has no figure either, because the state's data shows the wrong capacity for many programs. The downloadable JSON file also scores each state from 0 to 100 against the other states with a per-child figure; for staff ratios, fewer children per adult means a higher score.
- Live copy: https://backpr.com/data/child-care-capacity-by-state.json · Page on backpr.com: https://backpr.com/resources/child-care-capacity-by-state
- Cite as: BackPR (2026). Licensed childcare capacity by state: seats per 100 children (snapshot 2026-11-08). https://backpr.com/data/child-care-capacity-by-state.json. CC BY 4.0.

### Childcare cost by state: median weekly prices and share of family income

One record per state: the median of its counties' weekly childcare prices for infants, toddlers, preschool and school-age children in centers and family childcare homes, with cost as a share of median family income, from the U.S. Department of Labor Women's Bureau National Database of Childcare Prices (2022 for most states, the latest available year for the rest).

- Files: [`data/child-care-cost-by-state.csv`](data/child-care-cost-by-state.csv), [`data/child-care-cost-by-state.json`](data/child-care-cost-by-state.json) (51 records)
- Version 2022 · Last checked November 8, 2026
- Sources: U.S. Department of Labor, Women's Bureau, National Database of Childcare Prices (county file 2008-2022; technical report September 2024)
- Notes: Weekly full-time median prices from state market rate surveys, standardized by the Women's Bureau contractor; prices are in the dollars of the study year and are not inflation-adjusted. Many 2022 values are estimates between survey years or filled in from state data; see the technical report. Cost as a share of income is BackPR's calculation: weekly price x 52 divided by the county's median family income (ACS, same year). Each state's figure is the median of its county medians, not weighted by population.
- Live copy: https://backpr.com/data/child-care-cost-by-state.json · Page on backpr.com: https://backpr.com/resources/child-care-cost-by-state
- Cite as: BackPR (2026). Childcare cost by state, from the U.S. Department of Labor Women's Bureau National Database of Childcare Prices (2022 data). https://backpr.com/data/child-care-cost-by-state.json. CC BY 4.0.

### Childcare cost by county

Median weekly childcare prices by age and care type for 2,855 counties, with cost as a share of median family income.

- Files: [`data/child-care-cost-by-county.csv`](data/child-care-cost-by-county.csv), [`data/child-care-cost-by-county.json`](data/child-care-cost-by-county.json) (2855 records)
- Version 2022 · Last checked November 8, 2026
- Sources: U.S. Department of Labor, Women's Bureau, National Database of Childcare Prices (county file 2008-2022; technical report September 2024)
- Notes: Weekly full-time median prices from state market rate surveys, standardized by the Women's Bureau contractor; prices are in the dollars of the study year and are not inflation-adjusted. Many 2022 values are estimates between survey years or filled in from state data; see the technical report. Cost as a share of income is BackPR's calculation: weekly price x 52 divided by the county's median family income (ACS, same year).
- Live copy: https://backpr.com/data/child-care-cost-by-county.json · Page on backpr.com: https://backpr.com/resources/child-care-cost-by-state
- Cite as: BackPR (2026). Childcare cost by county, from the U.S. Department of Labor Women's Bureau National Database of Childcare Prices (2022 data). https://backpr.com/data/child-care-cost-by-county.json. CC BY 4.0.

### Youth program statistics 2026: nonprofits, state rules and registration software

How many youth program nonprofits there are, the state rules camps and childcare follow and what registration software companies publish about their prices, with each fact dated and sourced.

- Files: [`data/youth-program-statistics.csv`](data/youth-program-statistics.csv), [`data/youth-program-statistics.json`](data/youth-program-statistics.json) (25 records)
- Version 2026.12 · Last checked December 23, 2026
- Sources: IRS Exempt Organizations Business Master File, via BackPR's analysis; BackPR analysis of IRS and Census Bureau data; IRS records, by state, via BackPR's analysis; BackPR state rules library; 48 registration and management platforms in the BackPR pricing index, from each company's own pages (BackPR, which sells competing software, isn't counted)
- Notes: Each record is one fact, with the date of its data in as_of; last_checked is the day this file last changed. Facts about state rules are general information, not legal advice. BackPR sells registration software and isn't counted in the software facts.
- Live copy: https://backpr.com/data/youth-program-statistics.json · Page on backpr.com: https://backpr.com/resources/youth-program-statistics
- Cite as: BackPR (2026). Youth program statistics 2026: nonprofits, state rules and registration software (version 2026.12, updated December 23, 2026). https://backpr.com/data/youth-program-statistics.json. CC BY 4.0.

### Glossary: registration, payment and licensing terms for youth programs

Plain definitions of the registration, payment and licensing terms youth program directors run into, from 501(c)(3) and ACH to staff ratios and waivers.

- Files: [`data/glossary.csv`](data/glossary.csv), [`data/glossary.json`](data/glossary.json) (33 records)
- Version 2026.12 · Last checked December 23, 2026
- Sources: Written by BackPR
- Notes: General definitions, not legal, tax or accounting advice. last_checked is the day this file last changed.
- Live copy: https://backpr.com/data/glossary.json · Page on backpr.com: https://backpr.com/resources/glossary
- Cite as: BackPR (2026). Glossary: registration, payment and licensing terms for youth programs (version 2026.12, updated December 23, 2026). https://backpr.com/data/glossary.json. CC BY 4.0.

### Youth program directory statistics: centers, after-school programs and camps by state

Live counts of the childcare centers, school-age (after-school) programs, camps and other youth programs listed in BackPR's program finder, by state and program type, from official state and local licensing data. One record per state with listings. Updated daily on backpr.com; each file shows its update date.

- Files: [`data/finder-directory-stats.csv`](data/finder-directory-stats.csv), [`data/finder-directory-stats.json`](data/finder-directory-stats.json) (one record per state with listings: 37 states)
- Version: live · Updated daily on backpr.com and weekly here
- Sources: Each state's official licensing or program data, as listed on each state's finder page
- Notes: Home-based family childcare isn't listed. Counts cover the states that publish program data.
- Live copy: https://backpr.com/data/finder-directory-stats.json · Page on backpr.com: https://backpr.com/find
- Cite as: BackPR (2026). Youth program directory statistics (live data, updated [date shown in the file]). https://backpr.com/data/finder-directory-stats.json. CC BY 4.0.
<!-- datasets:end -->

## Ask an AI assistant about this data

MCP (Model Context Protocol) is the standard way AI assistants such as Claude and ChatGPT connect to outside data. The BackPR data MCP server lets an assistant answer questions using these datasets. It's public and read-only and needs no sign-in. Every result links to its source on backpr.com.

Server address: `https://backpr.com/ai/mcp` (listed in the [official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=com.backpr) as `com.backpr/data`)

- **Claude:** open **Customize**, then **Connectors**. Select **+** and choose **Add custom connector**. Name it "BackPR data" and paste the server address.
- **ChatGPT:** open **Plugins**, select **+** and choose **Add custom MCP server**. Name it "BackPR data", paste the server address and choose **No authentication**.
- **Claude Code:**

  ```bash
  claude mcp add --transport http --scope user backpr-data https://backpr.com/ai/mcp
  ```

- **Cursor** (`~/.cursor/mcp.json`):

  ```json
  { "mcpServers": { "backpr-data": { "url": "https://backpr.com/ai/mcp" } } }
  ```

- **VS Code** (`.vscode/mcp.json`):

  ```json
  { "servers": { "backpr-data": { "type": "http", "url": "https://backpr.com/ai/mcp" } } }
  ```

- **Codex:**

  ```bash
  codex mcp add backpr-data --url https://backpr.com/ai/mcp
  ```

### Run it on your own computer

This repository has its own MCP server. It reads the data files that come with it, makes no network requests once installed, and its source is in [`src/backpr_open_data/mcp_server.py`](src/backpr_open_data/mcp_server.py). Add it to Codex:

```bash
codex mcp add youth-data -- uvx --from git+https://github.com/BackPR/backpr-open-data backpr-data mcp
```

Or, in any client that uses a JSON config:

```json
{
  "mcpServers": {
    "youth-data": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/BackPR/backpr-open-data", "backpr-data", "mcp"]
    }
  }
}
```

Its tools: `get_state_rules`, `calculate_staff_needed`, `compare_ratios`, `find_states`, `get_child_care_cost`, `get_child_care_capacity`, `count_youth_nonprofits`, `find_registration_software` and `list_datasets`.

### The hosted server

The registration software tool answers only from the pricing index, which doesn't include BackPR.

Try asking: "What are the staff ratios for childcare centers in Texas?", "Which states require everyone to report child abuse?" or "Does a day camp in Texas need a license?"

The hosted server has 10 tools: `get_state_rules`, `list_states_by_rule`, `calculate_staff_needed`, `find_registration_software`, `find_programs`, `get_directory_stats`, `find_template`, `search_backpr`, `list_datasets` and `about_backpr`. Details: [backpr.com/ai](https://backpr.com/ai).

## Contributing

Code, tests, documentation and data corrections are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md), the [roadmap](ROADMAP.md) and the [open issues](https://github.com/BackPR/backpr-open-data/issues).

## License and citation

The code is under the [MIT License](LICENSE-CODE). The data is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to use, share and adapt, including commercially, as long as you credit BackPR and link to the source. The license covers BackPR's compilation and summaries. Text quoted from companies' websites stays theirs, and the linked state sources have their own terms.

Each dataset above has its own citation line. To cite the whole collection:

> BackPR (2026). BackPR open data for US youth programs [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23577823. Current version: https://backpr.com/ai. CC BY 4.0.

That DOI always points to the newest version. To cite a fixed snapshot, use the version DOI shown on the Zenodo page or a release of this repository. GitHub's "Cite this repository" button uses [`CITATION.cff`](CITATION.cff).

## Notes

- The state rules are general information, not legal advice. They summarize state law and state agency rules; cities and counties can add their own. Each record links to the state's official sources and to the exact section on backpr.com (for example https://backpr.com/resources/states/texas#ratios). Confirm requirements with your state licensing agency.
- Found an error? [Open a data correction](https://github.com/BackPR/backpr-open-data/issues/new?template=data-correction.yml) with a link to the official source, or email support@backpr.com. We'll check it, and if we got it wrong, we'll fix it and note the change on [backpr.com/changes](https://backpr.com/changes).
- Please don't edit the files in `data/` in a pull request: they're copied from backpr.com every Monday, so the change would be overwritten. Open a correction instead, and it's fixed at the source.
