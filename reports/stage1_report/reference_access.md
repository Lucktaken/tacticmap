# Report reference access audit

Checked December 9, 2026 (Eastern). The revised report has 21 active references. Each selected entry point was checked for matching content using normal HTTPS retrieval, the web reader, or the ordinary Chrome browser. Status 200 by itself was not accepted: several automated requests returned a challenge document instead of the cited article. No login, CAPTCHA solving, access-control workaround or subscription purchase was used.

Access is scoped below. A working abstract or bibliographic record is not a claim that the complete paper is freely available, and an accessible video page is not proof of reviewed speech or successful playback. These observations apply to this check, not a guarantee against future link rot.

| Key | Verified entry point | Readable scope | Verification |
|---|---|---|---|
| AP02 | [Angry Paul March 20 livestream, part 2 [translated title]](https://www.bilibili.com/video/BV1A3411p7ad/) | recording page metadata only | ordinary https |
| AP04 | [If Guardiola opened a database company in China [translated title]](https://www.modb.pro/db/1820680570255458304) | readable secondary fulltext | ordinary https and web reader |
| R01 | [Game style in soccer: what is it and can we quantify it?](https://www.tandfonline.com/doi/abs/10.1080/24748668.2016.11868892) | readable abstract | chrome browser |
| R02 | [Attacking and defensive styles of play in soccer: analysis of Spanish and English elite teams](https://researchonline.ljmu.ac.uk/id/eprint/3791/) | institutional record and accepted pdf | ordinary https and web reader |
| R03 | [Contextual Factors Impact Styles of Play in the English Premier League](https://www.jssm.org/hf.php?id=jssm-19-78.xml) | readable fulltext or official resource | ordinary https |
| R04 | [Searching for a Unique Style in Soccer](https://arxiv.org/abs/1409.0308) | readable fulltext or official resource | ordinary https |
| R05 | [Automatic Discovery of Tactics in Spatio-Temporal Soccer Match Data](https://people.cs.kuleuven.be/~jesse.davis/decroos-kdd18.pdf) | readable fulltext or official resource | ordinary https |
| R06 | [SoccerMix: Representing Soccer Actions with Mixture Models](https://tomdecroos.github.io/reports/ecml_2020.pdf) | readable fulltext or official resource | ordinary https |
| R07 | [Looking Beyond the Past: Analyzing the Intrinsic Playing Style of Soccer Teams](https://mlanthology.org/ecmlpkdd/2022/clijmans2022ecmlpkdd-looking/) | record and author code | ordinary https and web reader |
| R08 | [Data-driven detection of counterpressing in professional football](https://link.springer.com/article/10.1007/s10618-021-00763-7) | readable open fulltext | chrome browser and web reader |
| R09 | [Identifying playing styles in football using topic modeling](https://www.degruyterbrill.com/document/doi/10.1515/jqas-2025-0154/html) | readable open fulltext | chrome browser and web reader |
| R10 | [Methodology and evaluation in sports analytics: challenges, approaches, and lessons learned](https://lirias.kuleuven.be/retrieve/179dd2ff-3aff-46da-bd23-7041e4baef3f) | readable institutional pdf | ordinary https and web reader |
| R11 | [TacticAI: an AI assistant for football tactics](https://www.nature.com/articles/s41467-024-45965-x) | readable open fulltext | chrome browser |
| R12 | [Identifying Soccer Teams' Styles of Play: A Scoping and Critical Review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10123610/) | readable fulltext or official resource | ordinary https |
| D01 | [A public data set of spatio-temporal match events in soccer competitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC6817871/) | readable fulltext or official resource | ordinary https |
| D02 | [StatsBomb Open Data](https://github.com/hudl/open-data) | readable fulltext or official resource | ordinary https |
| D03 | [Metrica Sports Sample Data](https://github.com/metrica-sports/sample-data) | readable fulltext or official resource | ordinary https |
| I01 | [Enhanced Football Intelligence Explanation Document](https://www.fifatrainingcentre.com/media/native/world-cup-2022/Enhanced%20Football%20Intelligence%20EN.pdf) | readable fulltext or official resource | ordinary https |
| I02 | [Noureddine Boubou: Instilling a counter-pressing mind](https://www.fifatrainingcentre.com/en/practice/elite-sessions/transition-to-defending/counter-pressing.php) | readable fulltext or official resource | ordinary https |
| S01 | [Alonso adds to Bayern's Spanish influx](https://www.uefa.com/uefachampionsleague/news/0218-0e8bf56d7797-7ebf54c26d66-1000--alonso-adds-to-bayern-s-spanish-influx/) | readable official article | chrome browser and web reader |
| AI01 | [Codex](https://openai.com/codex/) | readable fulltext or official resource | ordinary https |

## Corrections and boundaries

- AP01: repeated HTTPS attempts timed out, the web reader could not open the source, and Chrome displayed ERR_CONNECTION_TIMED_OUT. Search-index availability did not establish a working source. AP01 was removed from the active report bibliography. Its old catalog entry and material codes are retained as historical discovery records, not primary evidence. No functioning public archive was recovered.
- AP04: the readable secondary article explicitly credits Angry Paul. It supplies the current textual account of the four schools, with secondary authorship made explicit. It is not a recovered copy of AP01 or authenticated original speech. Complete original-source verification remains unfinished.
- R01: Chrome opened the publisher abstract after its normal automatic checks. The selected URL now points directly to that abstract. No claim of free full-text access is made.
- R02: PubMed returned a check page, so the report now uses the LJMU institutional record with its linked accepted manuscript. Title/authors and the abstract match the cited study.
- R07: the old university PDF and the PDF linked from the author repository both returned 404. The report now links to a readable ML Anthology bibliographic record and the [author implementation](https://github.com/JeroenClijmans/MarkovSoccer), whose README explains the discrete-time Markov representation. Full paper access was not recovered, and the report makes no new claim from unavailable methods.
- R08 and R09: automated HTTP received a client-challenge page or empty 202 response. Ordinary Chrome rendered the open article and method sections; optional cookies were rejected. This is browser-verified content access, not an HTTP-only success claim.
- R10: the DOI redirect returned an automated challenge. The report now links to the readable 34-page institutional PDF with matching authors/title/DOI.
- R11: Chrome rendered the Nature article body. A separately labeled [2023 author preprint](https://arxiv.org/abs/2310.10553) provides an additional entry point; it is not presented as the identical 2024 journal version.
- S01: ordinary HTTP timed out, but Chrome and the web reader rendered the official UEFA article, byline/date and professional-tie passage.
- AP02: the Bilibili page title and metadata are reachable. Complete speech, original recording equivalence and playback are not claimed. The report does not derive tactical definitions from the recording title.

The machine-readable reference_access.csv records original and selected URLs, probe outcomes, verification methods and scope for all active entries plus retired AP01. The report validator checks that active citation keys and PDF URLs match this audited set and prevents AP01 from re-entering the bibliography. Numerical research outputs, the frozen proposal and archived v1 report/video are unchanged.
