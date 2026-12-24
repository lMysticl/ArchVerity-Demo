# Earlier recordings and maintainer checks

The [main page](../README.md) covers ArchVerity 7.5.2; its recordings show 7.4.0. This page keeps
the material recorded with older versions and the checks a maintainer runs.

## Older guides and videos

| Material | Recorded with |
| --- | --- |
| [Guided tour](PRODUCT_TOUR_EN.md), [маршрут на русском](PRODUCT_TOUR_RU.md), [MCP tour with 19 tools](MCP_TOUR_RU.md) | 5.8.2 |
| [ArchVerity in pictures, in Russian](VISUAL_GUIDE_RU.md), [feature and command index](FEATURE_CATALOG_RU.md) | 6.1.0 to 6.1.3 |
| [Three hard cases, native captures](../projects/hard-cases/README.md) | 6.1.0, repeated on 7.4.0 where noted |
| [Petclinic walkthrough, 49 seconds](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles#a-real-break-in-spring-petclinic-microservices), [MP4](media/archverity-5.0-route-break.mp4) | 5.0 |
| [HTTP article and video](FIRST_RESULT_ARTICLE_RU.md), [Kafka profiles article and video](KAFKA_PROFILES_ARTICLE_RU.md), [six Kafka exports](evidence/kafka-3.0.4/README.md) | 3.0.4 |
| [Measured engine results](evidence/engine-5.3.2-20261023/shipped-workspace.txt) | 5.3.2 |

The original labs used [5.8.2](https://plugins.jetbrains.com/plugin/34234-archverity-ai/versions/stable/1206577)
and [5.8.2-2024.3](https://plugins.jetbrains.com/plugin/34234-archverity-ai/versions/stable/1206580).

## Renamed tabs

ArchVerity 7.4.0 has the tabs **Check**, **Problems**, **Map** and, once it has something to show, **Agents**.
Developer Tools opens from the plug button.

The five primary tabs in the 5.8.2 tour are **Changes, Map, Problems, Agents and Tools**.

| Name in an older guide | Where it is in 5.8.2 | Where it is in 7.4.0 |
| --- | --- | --- |
| Overview, Changes → Summary | Changes → Summary | Check → My Changes |
| Review, Impact | Changes → Details | Check → Details |
| Diagnostics, Findings | Problems | Problems |
| Architecture, Topology | Map | Map → Graph |
| Inventory | Map → Inventory | Map → List |
| Relations | Map → Relations | Map → Links |
| Analyze Project | Map → Analyze Project | Scan Project, on Problems and Map |

An old verdict also reflects its analyzer. A historical `UNKNOWN` is not the
expected answer of a current run.

## Maintainer checks

The 62 legacy function groups remain as an index. Their recipes and the
registered controls are checked against the 5.8.2 source. The
[coverage crosswalk](DEMO_COVERAGE.md) compares registrations with 7.4.0.

```powershell
python -B -X utf8 suite-support/check_suite.py --plugin-source <plugin-source-root> --require-source
python -B -X utf8 suite-support/check_stable_coverage.py --plugin-source <plugin-source-root>
python -B -X utf8 -m unittest discover -s suite-support -p 'test_*.py' -v
```

Record a run with the [run record template](RUN_RECORD.md).
[Environment prerequisites](ENVIRONMENT_CHECKS_RU.md) · [Verification plan](DEMO_PLAN.md) ·
[Dated verification records](VERIFICATION_RU.md) · [Results and limits for 5.8.2](CURRENT_VERIFICATION_RU.md)

A prepared input, a compiled sample and an observation in the installed plugin
are different evidence. Keep them apart in every record.
