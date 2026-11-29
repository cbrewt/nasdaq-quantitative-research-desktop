# Nasdaq Quantitative Research V2.0

**Windows Desktop Edition | Python · PySide6 · MySQL**

A database-driven desktop application for Nasdaq stock screening, technical analysis, historical trade simulation, and reproducible financial research.

**Project status:** Version 2.0 completed and formally accepted on November 27, 2026, within the documented verification scope.

**Developer:** Randy Purcell

**Portfolio:** [GitHub](https://github.com/cbrewt) · [CodeBrew Technologies](https://codebrewt.com)

## Engineering highlights

| Accomplishment | Documented result |
|---|---|
| Development lifecycle | 12 milestones completed and formally accepted |
| Automated quality assurance | 53 tests passed across nine suites at the Milestone 11 QA gate |
| Relational database | 14 MySQL tables |
| Referential integrity | 19 foreign keys checked; zero orphan records in the verified recovery dataset |
| Database recovery | All 14 extended table checksums matched during populated recovery testing |
| Technical visualization | Six charts visually verified in Windows |
| Research Mode offline replay | 79 screening matches, 7,910 historical signals, 2,026 simulated trades reproduced |
| Strict Mode offline replay | Six screening matches, 32 historical signals, 17 simulated trades reproduced |

These are historical verification results, not a claim that every possible workload or market-data scenario has been tested. See the [release notes and QA record](docs/RELEASE_NOTES.md) for the test boundaries. Final product acceptance was recorded on November 27, 2026. Historical checkpoint records are retained for traceability.

## Application screenshots

Authentic captures from the Windows V2.0 desktop application. Database persistence was not connected during these captures.

### Stock screening

![Research Mode screening results](docs/screenshots/screening-interface.png)

Research Mode evaluated 3,429 securities and displayed 90 qualifying candidates for the completed sessions from October 29 through November 27, 2026.

### Technical analysis

![Individual security technical analysis](docs/screenshots/technical-analysis.png)

Transparent five-point scoring with historical closing prices, volume, MACD, signal lines and histogram visualization. The lower charts are outside the captured viewport.

### Historical simulation

![Historical simulation workspace](docs/screenshots/historical-simulation.png)

Two-year historical simulation displaying 8,890 signals and 2,293 completed simulated trades, with a five-session holding period and 0.50% round-trip cost. The local report path is redacted. Current-candidate selection introduces survivorship and selection bias; these results do not establish investment performance.

## Application capabilities

- **Stock screening:** configurable closing-price range and minimum percentage gain, a 21-completed-session observation window, reverse-split exclusion, and sortable/filterable results.
- **Research Mode:** broad candidate discovery with transparent technical scoring rather than mandatory momentum qualification.
- **Strict Mode:** preserves the original momentum qualification rules.
- **Technical analysis:** MACD, signal line, histogram, RSI, relative volume, and median daily dollar trading volume; six charts display completed live-scan data.
- **Historical simulation:** configurable historical period, holding period, and simplified transaction costs; trade-level performance statistics and integrated Word reports.
- **Desktop responsiveness:** background screening, progress reporting, and cooperative cancellation.
- **Database integration:** research history, screening and simulation results, report references, and captured research inputs for reproducibility.

## Technology stack

| Component | Technology |
|---|---|
| Operating system | Windows 11 Pro (64-bit) |
| Programming language | Python 3.14.2 |
| Desktop framework | PySide6 / Qt |
| Relational database | MySQL |
| Database connectivity | MySQL Connector/Python |
| Data analysis | pandas, NumPy |
| Market data | yfinance |
| Report generation | python-docx |
| Development tools | Visual Studio Code, Git, GitHub |

See [requirements.txt](requirements.txt) and [requirements-lock.txt](requirements-lock.txt) for the recorded dependency inventory.

## Software architecture

The approved architecture separates the desktop interface, application coordination, quantitative domain, and infrastructure. Version 2.0 integrates the preserved Version 1.2 engine through controlled adaptation rather than replacing its calculation methodology.

```text
Presentation (PySide6)
          |
          v
Application services and interface contracts
          |
          +--> Quantitative domain / preserved V1.2 engine
          |
          +--> Infrastructure implementations
                - Market data acquisition
                - MySQL repositories
                - Reporting and serialization
                - Filesystem operations
```

Key design concerns include modularity, parameterized SQL, explicit transaction handling, isolated database access, input validation, thread-safe cooperative screening cancellation, and reproducible research inputs.

See the [architecture record](docs/ARCHITECTURE.md) and [architectural decisions](DECISIONS.md) for design context.

## Database engineering and reproducibility

The dedicated 14-table MySQL research database supports persistent screening results, historical simulations, associated reports, and captured research inputs. Database design includes relational constraints, numbered schema migrations, a dedicated least-privilege application account, and backup and recovery procedures.

Selected Research and Strict Mode runs were replayed offline against captured engine-boundary inputs. The QA record documents controlled comparisons with the original V1.2 engine, including the limits of those comparisons. CAL-001 extends calendar handling for verified pre-listing absence; it does not authorize filling missing prices or bypassing calendar validation.

Credentials, private SQL dumps, operational backups, and local reports belong outside Git. The application password is entered at runtime and held in memory. Database administration is separate from routine application operation.

## Quantitative methodology

The default screen uses closing prices from $1 to $10, a minimum gain of 10%, and 21 completed trading sessions (20 close-to-close intervals). Identified reverse splits and unverifiable split histories are excluded under the preserved rules.

Each satisfied technical condition contributes one point:

| Condition | Points |
|---|---:|
| MACD greater than zero | 1 |
| MACD histogram greater than zero | 1 |
| At least three consecutive histogram increases | 1 |
| RSI from 50 through 70, inclusive | 1 |
| Relative volume greater than 1.0 | 1 |
| **Maximum score** | **5** |

MACD uses 12/26/9 periods, RSI uses 14 periods, and relative volume compares the current session with the previous 20 sessions. An unavailable score is distinct from zero. These indicators describe observed characteristics; they are not forecasts.

Historical simulation defaults are two years, five holding sessions, and a 0.50% round-trip cost. Simulated entry occurs at the next session's open, and exit occurs at the final holding session's close. Same-security overlapping trades are excluded. Signal calculations observe signal-date information boundaries.

See the [Quantitative Preservation Contract](docs/QUANTITATIVE_CONTRACT.md).

## Local setup and operation

The verified deployment is a local Windows installation using a provisioned Python virtual environment and MySQL service. A complete fresh-machine installation has not been verified. No standalone installer or redistributable executable is provided.

### Prerequisites

- Windows 11 Pro and Python 3.14.2 (the tested environment).
- Git and a local MySQL 8.0 service.
- The approved research schema and a dedicated application account, provisioned separately using the repository's database documentation and migrations.
- Internet access for live market data.

To obtain the source and prepare an isolated environment, run the following from PowerShell. These are proposed rebuild steps based on the documented dependency inventory, not a certified clean-install procedure:

```powershell
git clone https://github.com/cbrewt/nasdaq-quantitative-research-desktop.git
Set-Location nasdaq-quantitative-research-desktop
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip check
```

Review the database configuration and dependency installation before attempting to run live research. Do not use an administrator account for routine application access. See the [backup and recovery guide](docs/BACKUP_RECOVERY.md) for rebuild precautions and the known limits of environment recreation.

### Launch

In the provisioned project directory:

```powershell
.\.venv\Scripts\python.exe .\launch_desktop.py
```

An existing Windows desktop shortcut can also launch the application. In Settings, connect to the dedicated local MySQL research database using the application account password.

### Typical research workflow

1. Enter the screening parameters and select Research or Strict Mode.
2. Run a live screen and review qualified securities.
3. Select a result for individual technical analysis.
4. Optionally run historical simulation using the completed scan's candidates and settings.
5. Generate Word reports and review persisted research history when MySQL is connected.

Sample results are fictional demonstration data, not live market research. For detailed controls and troubleshooting, see the [user guide](docs/USER_GUIDE.md).

## Testing and verification

The Milestone 11 QA gate recorded 53 successful automated tests across nine suites at revision `875bd60`. Subsequent branding-only changes at `868afe5` passed syntax and Windows visual checks. Verification also covered selected offline replays, controlled baseline comparisons, database recovery, permission probes, desktop startup, chart rendering, and research-history retrieval.

The original V1.2 source and protected archives were retained. Final source ZIP, Git bundle, and MySQL backup verification and formal product acceptance were completed locally on November 27, 2026. Release documentation commit: `0197734`, independently verified on GitHub and preserved by the `v2.0.0` release tag.

See [release notes](docs/RELEASE_NOTES.md), [milestone records](MILESTONES.md), and [backup and recovery](docs/BACKUP_RECOVERY.md). These records document historical verification checkpoints and final project closure within the accepted verification scope.

## Research and deployment limitations

- The research universe is not a historical point-in-time Nasdaq universe; present-day candidate selection and survivorship bias remain.
- Market data may be revised, and corporate-action records may be incomplete. Indicator warmup history can affect calculations.
- Historical simulations use simplified transaction costs and no portfolio capital-allocation model. Individual trade statistics are not portfolio returns.
- Controlled regression comparisons do not establish universal equivalence. Older output-only runs without full captured inputs cannot be replayed.
- Historical simulation cancellation and saved-history chart reconstruction are not implemented. Screening cancellation is cooperative.
- Observed performance was accepted, but no formal live workload benchmark was performed.
- The verified deployment is local Windows with Python and MySQL; full fresh-machine recreation remains unverified.

This application is a research and software engineering project. It does not execute brokerage orders, provide a guarantee of investment performance, or constitute investment advice.

## Project documentation

| Document | Purpose |
|---|---|
| [User guide](docs/USER_GUIDE.md) | Application operation and troubleshooting |
| [Architecture](docs/ARCHITECTURE.md) | Approved design and layer boundaries |
| [Quantitative contract](docs/QUANTITATIVE_CONTRACT.md) | Preserved research rules and calculation requirements |
| [Release notes](docs/RELEASE_NOTES.md) | Historical QA evidence and known limitations |
| [Backup and recovery](docs/BACKUP_RECOVERY.md) | Operational backup and isolated recovery procedures |
| [Roadmap](ROADMAP.md) | Original twelve-milestone development plan |
| [Milestones](MILESTONES.md) | Historical acceptance and verification records |
| [Decisions](DECISIONS.md) | Architectural decision records |

Historical documentation is retained for traceability. Version 2.0 development is closed; further functional enhancements require a separate development initiative.

## About the developer

Randy Purcell — software and database developer focused on Python, PHP, MySQL, relational database architecture, and AI-assisted software engineering with human oversight, testing, and verification.

[Developer profile](https://github.com/cbrewt) · [LedgerCore](https://github.com/cbrewt/LedgerCore) · [CodeBrew Technologies](https://codebrewt.com)
