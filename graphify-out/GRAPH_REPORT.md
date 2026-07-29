# Graph Report - C:\prj\MyAgentSearch  (2026-07-29)

## Corpus Check
- 104 files · ~57,889 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1239 nodes · 2531 edges · 86 communities (75 shown, 11 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 312 edges (avg confidence: 0.58)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- YouTube and OpenCLI Diagnostics
- Media Transcription Pipeline
- Cookie Credential Security
- Installation and MCP Configuration
- V2EX Channel
- Twitter Credential Handling
- CLI and Browser Import
- Configuration Command Security
- Configuration Persistence Tests
- Reddit Backend Routing
- Bilibili Backend Routing
- Channel Contract Tests
- Xiaohongshu Channel Tests
- Secure Configuration Storage
- Doctor Health Checks
- Channel Registry
- Social Site Channels
- Safe Paths and MCP Config
- Skill Install Lifecycle
- Private File Writes
- Xueqiu API Tests
- Xiaohongshu Result Formatting
- Authentication Security Boundaries
- URL Host Validation
- Xueqiu Channel Tests
- Update Watch Workflow
- Internet Retrieval Architecture
- Version Update Tests
- RSS Channel
- Web Reader Channel
- Executable Probe Logic
- Mutable Config Operations
- Process Probe Utilities
- Agent Reach Architecture
- MCPorter Config Inspection
- Cookie File Permissions
- Xiaohongshu Backend Architecture
- Update and Backend Verification
- YouTube Dependency Setup
- Doctor Reporting
- Agent Reach Core API
- MCP Status Server
- Contributor Project Guidance
- Authentication Guidance Tests
- Transcription Orchestration Tests
- Xiaohongshu Backend Checks
- Project Documentation Overview
- GitHub Channel Security
- Xueqiu Data Retrieval
- Agent Skill Developer Tools
- Video and Podcast Retrieval
- Troubleshooting Authentication
- Reddit Channel Tests
- CI Packaging Pipeline
- Exa Search Channel
- GitHub Channel Tests
- Xiaohongshu Cookie Import
- Exa and Reddit Search Setup
- Manual Cookie Export
- Installation and Doctor Workflow
- Localized README Content
- Twitter Cookie Configuration Tests
- URL Security Tests
- OpenCLI Social Channels
- LinkedIn MCP Channel
- Xueqiu Cookie Session
- Channel Evolution History
- Xiaoyuzhou Installation
- Social Media Retrieval Strategy
- Dependency Locking
- Test Environment Isolation
- Transcription Provider Tests
- Friend Link Specification
- Xueqiu Post Parsing
- Search Tool Selection
- Web Reading Tools
- Installation Security Isolation
- Optional Feature Configuration
- Groq Transcription Setup
- Xiaoyuzhou Shell Transcriber
- Integration Test Script
- Upstream Sync Script
- Doctor Config Propagation
- Agent Reach Package

## God Nodes (most connected - your core abstractions)
1. `Config` - 87 edges
2. `YouTubeChannel` - 51 edges
3. `RedditChannel` - 50 edges
4. `V2EXChannel` - 50 edges
5. `XueqiuChannel` - 49 edges
6. `XiaoHongShuChannel` - 41 edges
7. `Channel` - 38 edges
8. `BilibiliChannel` - 31 edges
9. `TestXiaoHongShuChannel` - 28 edges
10. `main()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `LinkedIn Scraper MCP` --semantically_similar_to--> `LinkedIn MCP Channel`  [INFERRED] [semantically similar]
  agent_reach/skill/references/career.md → CHANGELOG.md
- `Installer Doctor and Configuration Layer` --semantically_similar_to--> `Internet Capability Layer`  [INFERRED] [semantically similar]
  CLAUDE.md → README.md
- `Direct Upstream Tool Boundary` --semantically_similar_to--> `Direct Upstream Command Usage`  [INFERRED] [semantically similar]
  CLAUDE.md → llms.txt
- `Branch PR and Test Contribution Gate` --semantically_similar_to--> `Contributor Guide`  [INFERRED] [semantically similar]
  CLAUDE.md → CONTRIBUTING.md
- `Cookie and Browser Session Boundaries` --semantically_similar_to--> `Login-Backed Platform Boundaries`  [INFERRED] [semantically similar]
  README.md → agent_reach/skill/SKILL_en.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Capability Layer and Backend Routing** — claude_capability_layer, readme_internet_capability_layer, readme_ordered_backend_routing, agent_reach_skill_skill_internet_capability_router [INFERRED 0.95]
- **Credential and Browser Session Safety Boundaries** — readme_authentication_boundaries, agent_reach_guides_setup_twitter_explicit_runtime_credentials, agent_reach_guides_setup_xiaohongshu_login_boundary, agent_reach_skill_skill_en_auth_boundaries [INFERRED 0.95]
- **Development Quality and Packaging Gates** — constraints_reproducible_environment, contributing_quality_checks, claude_contribution_gate, _github_workflows_pytest_wheel_gate [INFERRED 0.95]
- **Localized Agent Reach Overviews** — docs_readme_en_agent_reach_overview, docs_readme_ja_agent_reach_overview, docs_readme_ko_agent_reach_overview [EXTRACTED 1.00]
- **Explicit User-Controlled Authentication** — agent_reach_skill_references_social_xiaohongshu_authentication_boundary, docs_cookie_export_explicit_credential_handling, docs_install_human_only_authentication_steps, docs_readme_en_local_cookie_privacy [INFERRED 0.95]
- **Backend Routing Lifecycle** — agent_reach_skill_references_social_xiaohongshu_backend_routing, docs_install_active_backend_routing, docs_readme_en_ordered_backend_lists, docs_readme_en_backend_health_probing, docs_update_backend_coexistence [INFERRED 0.85]
- **Broad Multi-Platform Research Flow** — agent_reach_skill_skill_broad_research_multi_platform_synthesis, agent_reach_skill_references_search_exa_technical_search, agent_reach_skill_references_social_social_platform_backend_routing, agent_reach_skill_references_video_source_specific_media_retrieval [EXTRACTED 1.00]
- **Credential and Session Safety Flow** — docs_install_credential_risk_boundary, docs_cookie_export_manual_cookie_editor_export, docs_cookie_export_doctor_only_twitter_credentials, docs_cookie_export_xiaohongshu_session_boundary, docs_troubleshooting_twitter_runtime_credentials_and_fallbacks [INFERRED 0.95]
- **Install Operate and Update Lifecycle** — docs_install_environment_aware_installation, docs_install_doctor_final_verification, docs_readme_en_doctor_active_backend, docs_update_conservative_upstream_refresh, docs_update_update_verification [INFERRED 0.95]

## Communities (86 total, 11 thin omitted)

### Community 0 - "YouTube and OpenCLI Diagnostics"
Cohesion: 0.07
Nodes (56): _extension_installed_on_disk(), _fetch_daemon_status(), opencli_status(), opencli_summary(), OpenCLIStatus, True only when the backend is provably usable now. Only a live daemon…, Probe OpenCLI install + daemon/extension state without side effects., One-line state description for channel messages / install output. (+48 more)

### Community 1 - "Media Transcription Pipeline"
Cohesion: 0.06
Nodes (45): _assert_safe_public_url(), chunk_audio(), compress_audio(), download_audio(), _is_private_ip(), MissingDependency, NoProviderConfigured, _probe_audio_duration() (+37 more)

### Community 2 - "Cookie Credential Security"
Cohesion: 0.06
Nodes (52): BrowserConfigResult, _chromium_user_data_dir(), ChromiumPaths, configure_from_browser(), extract_all(), list_browser_profiles(), _platform_spec(), PlatformSpec (+44 more)

### Community 3 - "Installation and MCP Configuration"
Cohesion: 0.07
Nodes (38): configured_server_names(), McporterConfigError, ValueError, Return exact configured server names from ``mcporter ... --json``. Paths,…, Raised when mcporter configuration is not trustworthy., _cmd_install(), _cmd_setup(), _cmd_uninstall() (+30 more)

### Community 4 - "V2EX Channel"
Cohesion: 0.08
Nodes (22): _get_json(), Any, 获取单个帖子详情和回复列表。 Args: topic_id: 帖子 ID（从 URL https://www.v2ex.com/t/<id> 中获取）…, Fetch *url* and return parsed JSON. Raises on HTTP/network errors., 获取用户信息。 Args: username: V2EX 用户名 Returns a dict with keys: id, username, url,…, 搜索帖子。 注意：V2EX 公开 API 暂不支持全文搜索端点（/api/search.json 不可用）。 本方法通过 Jina Reader 代理…, 获取热门帖子列表。 Returns a list of dicts with keys: title, url, replies, node_name,…, 获取指定节点的最新帖子。 Args: node_name: 节点名称，如 "python"、"tech"、"jobs" limit: 最多返回条数… (+14 more)

### Community 5 - "Twitter Credential Handling"
Cohesion: 0.11
Nodes (26): OpenCLI candidate. None = not installed., Inspect legacy bird credentials without launching browser fallback., Return saved credentials missing from the current process environment. The…, Probe candidates in order; first fully-usable backend wins.…, Inspect explicit credentials without starting twitter-cli. Upstream ``twitter…, twitter_cli_child_env(), TwitterChannel, _forbid_subprocess() (+18 more)

### Community 6 - "CLI and Browser Import"
Cohesion: 0.08
Nodes (16): _configure_logging(), _ensure_utf8_console(), main(), Best-effort Windows console UTF-8 setup for CLI runtime only., Suppress loguru output unless --verbose is set., 桌面 → OpenCLI;服务器 → rdt-cli(钉 git 源)。, TestCLI, A typo in --channels fails before config or system installation starts. (+8 more)

### Community 7 - "Configuration Command Security"
Cohesion: 0.08
Nodes (26): _cmd_configure(), _parse_twitter_cookie_input(), Set a config value and test it, or auto-extract from browser., Parse Twitter cookie input from either separate values or a cookie header., parametrize, Twitter/XHS browser stores are never opened by the automatic importer., Installer writes the first config directory that real yt-dlp reads., A missing, old, or unknown yt-dlp must not receive a fatal option. (+18 more)

### Community 8 - "Configuration Persistence Tests"
Cohesion: 0.11
Nodes (4): Config, Return config as dict (masks sensitive values)., Manages Agent Reach configuration., TestConfig

### Community 9 - "Reddit Backend Routing"
Cohesion: 0.14
Nodes (22): Probe candidates in order; first fully-usable backend wins., OpenCLI candidate. None = not installed., Inspect rdt's saved credential without invoking its auto-refresh., RedditChannel, _opencli(), test_can_handle_matches_reddit_hosts(), test_can_handle_rejects_non_reddit(), test_check_all_errors_returns_error_and_no_active_backend() (+14 more)

### Community 10 - "Bilibili Backend Routing"
Cohesion: 0.14
Nodes (10): BilibiliChannel, Zero-dependency search API fallback. None = unreachable., Return True if Bilibili search API responds with code 0., Probe candidates in order; first fully-usable backend wins., bili-cli candidate. None = not installed., OpenCLI candidate. None = not installed., _search_api_ok(), 多后端：bili-cli > OpenCLI > 搜索 API。yt-dlp 已退出 B站（412 实锤）。 (+2 more)

### Community 11 - "Channel Contract Tests"
Cohesion: 0.13
Nodes (21): get_all_channels(), Get all registered channels., _fake_run_ok(), YouTube should warn when only Node.js is installed but no yt-dlp config exists., Pretend any probed CLI executes fine and prints a version., Windows guidance should use a PowerShell-style yt-dlp config command., YouTube should return ok when Deno is installed (no config needed)., Every channel exposes active_backend (default None, or str once set). (+13 more)

### Community 12 - "Xiaohongshu Channel Tests"
Cohesion: 0.19
Nodes (8): XiaoHongShuChannel, 服务器场景：OpenCLI 未装、mcp 服务可达且 mcporter 已接入 → mcp 获胜。, Paths and URLs are not valid server-name health signals., XHS remediation must remain on the explicit Cookie-Editor path., 多后端选择逻辑：OpenCLI > xiaohongshu-mcp > xhs-cli，第一个完整可用者获胜。, 隔离 OpenCLI / mcp 候选，让测试聚焦目标后端。 opencli: None 表示未安装；否则传入 (status, message) 二元组。, OpenCLI 完整可用时按序获胜，即使 xhs-cli 也完整可用。, TestXiaoHongShuChannel

### Community 13 - "Secure Configuration Storage"
Cohesion: 0.15
Nodes (18): _atomic_write_yaml(), ConfigError, ConfigSecurityError, Path, RuntimeError, Create config directory if it doesn't exist., Load config from YAML file., Base class for configuration errors safe to show to the user. (+10 more)

### Community 14 - "Doctor Health Checks"
Cohesion: 0.13
Nodes (16): Check all channel availability., check_all(), Check all channels and return status dict. A single misbehaving channel must…, fixture, 渠道单例上一轮的 active_backend 不得泄漏进本轮异常结果(Codex review 发现)。, Doctor is the final trust boundary for unexpected channel errors., Expected channel messages must pass through the same trust boundary., Run the real Doctor collector with deterministic external probes. (+8 more)

### Community 15 - "Channel Registry"
Cohesion: 0.20
Nodes (6): ABC, Channel, Base class for all channels., Check if this channel can handle this URL., Candidate backends in probe order, honoring the user override. The config key…, Check if this channel's upstream tool is available. Returns (status, message)…

### Community 16 - "Social Site Channels"
Cohesion: 0.20
Nodes (10): FacebookChannel, get_channel(), Get a channel by name., InstagramChannel, XiaoyuzhouChannel, ffmpeg which 命中但 exec 失败（pip 假 ffmpeg 断链）→ error + 重装处方。, TestChannelRegistry, TestOpenCLISiteChannels (+2 more)

### Community 17 - "Safe Paths and MCP Config"
Cohesion: 0.16
Nodes (16): McporterConfigInspection, Path, Read-only helpers for interpreting mcporter configuration., Minimal, non-secret routing facts from one mcporter config layer., _read_config_object(), _select_config_layers(), _clean_comment(), _clean_note() (+8 more)

### Community 18 - "Skill Install Lifecycle"
Cohesion: 0.13
Nodes (13): _cmd_skill(), _install_skill(), Install Agent Reach as an agent skill (OpenClaw / Claude Code / .agents)., Remove SKILL.md from all known agent skill directories., Manage agent skill registration., _uninstall_skill(), Test skill install and uninstall via CLI helpers., Package resources should expose both default and English skill markdown files. (+5 more)

### Community 19 - "Private File Writes"
Cohesion: 0.14
Nodes (16): _cmd_transcribe(), Transcribe a URL or local audio file via Whisper (Groq → OpenAI fallback)., Sync Twitter credentials to ~/.config/xfetch/session.json (legacy xreach…, _sync_xfetch_session(), skipif, Security regressions for local credential and tool configuration writes., test_atomic_private_text_write_is_0600(), test_legacy_bird_sync_refuses_target_symlink() (+8 more)

### Community 20 - "Xueqiu API Tests"
Cohesion: 0.15
Nodes (4): _ensure_cookies() should inject cookies from the config file., _get_json() must send Referer and a browser-like User-Agent., TestXueqiuChannel, FakeResponse

### Community 21 - "Xiaohongshu Result Formatting"
Cohesion: 0.18
Nodes (8): format_xhs_result(), Clean XHS API response, keeping only useful fields. Handles both single note…, _cmd_format(), Clean and format platform API output from stdin., Test format_xhs_result strips redundant fields., Handle {"items": [...]} wrapper from search_feeds., Handle notes nested under 'note_card'., TestFormatXhsResult

### Community 22 - "Authentication Security Boundaries"
Cohesion: 0.12
Nodes (17): Explicit Twitter Runtime Credentials, Opt-In Legacy Credential Synchronization, Manual Cookie-Editor Export, Twitter CLI Backend, Twitter Advanced Setup Guide, XiaoHongShu Backend Order, Same-Domain Cookie-Editor Import, XiaoHongShu Docker MCP Backend (+9 more)

### Community 23 - "URL Host Validation"
Cohesion: 0.13
Nodes (5): domain_matches(), host_matches(), Security helpers for untrusted URLs., Return whether *url* has an exact allowed host or a real subdomain. Only…, Match a hostname/cookie domain exactly or as a real subdomain.

### Community 24 - "Xueqiu Channel Tests"
Cohesion: 0.24
Nodes (15): XueqiuChannel, test_can_handle_matches_xueqiu_hosts(), test_check_never_reads_browser_cookie_store_implicitly(), test_check_validates_detail_quote_endpoint(), test_check_warn_on_exception(), test_check_warn_when_quote_empty(), test_get_hot_posts_tolerates_bad_data_field(), test_get_hot_posts_truncates_text_to_200_chars() (+7 more)

### Community 25 - "Update Watch Workflow"
Cohesion: 0.14
Nodes (16): _classify_github_response_error(), _classify_update_error(), _cmd_check_update(), _cmd_watch(), _github_get_with_retry(), _is_newer_version(), Classify update-check errors for user-friendly diagnostics., Map internal error kinds to user-facing text. (+8 more)

### Community 26 - "Internet Retrieval Architecture"
Cohesion: 0.16
Nodes (16): Authenticated LinkedIn Scraper Workflow, Jina Reader LinkedIn Fallback, Development Tool Responsibility Split, GitHub CLI Development Workflow, Exa Technical and Code Search, Layered Web Content Retrieval, RSS Feed Parsing, Broad Research Multi-Platform Synthesis (+8 more)

### Community 27 - "Version Update Tests"
Cohesion: 0.12
Nodes (5): 发版窗口期本地装了 main(更新)时,不能提示"有更新"诱导降级。, watch 与 check-update 同语义:本地领先远端 release 时不提示更新。, TestCheckUpdateRetry, TestVersionCompare, TestWatchVersionCompare

### Community 28 - "RSS Channel"
Cohesion: 0.20
Nodes (6): RSSChannel, can_handle URL patterns + the three check() branches (ok / off / error)., feedparser not installed → off + pip install prescription., Installed but crashes at import time (half-broken install) → error + reinstall…, A previously healthy instance must not keep a stale active_backend., TestRSSChannel

### Community 29 - "Web Reader Channel"
Cohesion: 0.25
Nodes (11): 通过 Jina Reader 读取网页，返回 Markdown 全文。, WebChannel, A urlopen() return value usable as a context manager., _resp(), test_can_handle_accepts_any_url(), test_check_is_ok_and_touches_no_network(), test_read_decodes_utf8_body(), test_read_prepends_https_for_schemeless_url() (+3 more)

### Community 30 - "Executable Probe Logic"
Cohesion: 0.30
Nodes (13): probe_command(), Actually execute `cmd *args` and classify the result. Intended for SIDE-EFFECT-…, _make_executable(), skipif, First call fails (exit 1), second succeeds — retries=1 should return ok., A stale venv shim: which() finds it, exec raises FileNotFoundError., test_broken_shebang_detected_as_broken(), test_exit_127_classified_as_broken() (+5 more)

### Community 31 - "Mutable Config Operations"
Cohesion: 0.16
Nodes (10): ConfigReadOnlyError, Any, Save config atomically, refusing mutation in read-only mode., Get a config value. Also checks environment variables (uppercase)., Set a config value and save., Delete a config key and save., Raised when code tries to mutate an explicitly read-only config., fixture (+2 more)

### Community 32 - "Process Probe Utilities"
Cohesion: 0.22
Nodes (11): Prescription for a broken (stale-venv) CLI install., reinstall_hint(), _run_once(), mcporter_utf8_env_args(), Subprocess helpers for consistent cross-platform text handling., Return an environment that forces Python child processes into UTF-8 mode., Return mcporter --env arguments for UTF-8 Python stdio servers., utf8_subprocess_env() (+3 more)

### Community 33 - "Agent Reach Architecture"
Cohesion: 0.15
Nodes (14): Installer Selector and Router, Direct Upstream Tool Architecture, Agent Reach English Overview, Browser Operation Boundary, Agent Reach Capability Layer, Direct Upstream Invocation, Local Cookie Privacy, Platform Access Barriers (+6 more)

### Community 34 - "MCPorter Config Inspection"
Cohesion: 0.29
Nodes (12): inspect_mcporter_config(), Read the effective local mcporter config without starting mcporter. An explicit…, Read-only mcporter configuration inspection tests., test_ancestor_symlink_config_is_rejected(), test_explicit_config_is_the_only_layer(), test_home_and_project_layers_are_merged(), test_invalid_json_fails_closed(), test_machine_output_parser_remains_available_for_install_flows() (+4 more)

### Community 35 - "Cookie File Permissions"
Cohesion: 0.36
Nodes (12): Write Twitter credentials to ~/.config/bird/credentials.env for bird CLI. bird…, _sync_bird_env(), _owner_only(), _owner_only_dir(), skipif, Tokens containing ", $, `, ; etc. must not break out of the assignment. Prior…, test_configure_xhs_cookies_tightens_local_fallback_file(), test_sync_bird_env_quotes_shell_metachars() (+4 more)

### Community 36 - "Xiaohongshu Backend Architecture"
Cohesion: 0.17
Nodes (13): Facebook and Instagram via OpenCLI, Reddit Backend Routing, Social Media and Community, V2EX Public API, xhs-cli Legacy Backend, XiaoHongShu Authentication Boundary, XiaoHongShu Backend Routing, xiaohongshu-mcp Backend (+5 more)

### Community 37 - "Update and Backend Verification"
Cohesion: 0.18
Nodes (13): Doctor Final Verification, Dedicated Workspace Isolation, Backend Health Probing, Doctor Active Backend Selection, Ordered Backend Lists, Ordered Primary and Fallback Backend Routing, Backend Coexistence, Conservative Upstream Tool Refresh (+5 more)

### Community 38 - "YouTube Dependency Setup"
Cohesion: 0.20
Nodes (11): _parse_ytdlp_version(), Return a comparable stable yt-dlp release tuple, if recognised., _install_system_deps(), Install system-level dependencies: gh CLI, Node.js (for mcporter)., get_ytdlp_config_dir(), get_ytdlp_config_path(), Return yt-dlp's first user config directory. yt-dlp checks…, Return the yt-dlp user config file path for this OS. (+3 more)

### Community 39 - "Doctor Reporting"
Cohesion: 0.18
Nodes (10): _cmd_doctor(), Get formatted health report., format_report(), _name_msg(), Render one channel line; show the active backend when there is a choice., Format results as a readable text report (with Rich markup)., If Doctor is truly read-only, even the sandbox remains empty., test_doctor_leaves_sandbox_home_unchanged() (+2 more)

### Community 40 - "Agent Reach Core API"
Cohesion: 0.23
Nodes (5): AgentReach, Give your AI Agent eyes to see the entire internet. This class provides health-…, eyes(), fixture, TestAgentReach

### Community 41 - "MCP Status Server"
Cohesion: 0.24
Nodes (7): create_server(), main(), _FakeServer, _install_fake_mcp(), Security boundaries for the optional Agent Reach MCP server., test_mcp_status_exception_credentials_are_scrubbed(), test_mcp_status_uses_read_only_config()

### Community 42 - "Contributor Project Guidance"
Cohesion: 0.18
Nodes (12): Graphify Query-First Workflow, Workspace Agent Instructions, PowerShell 7 Shell Priority, Agent Reach Project Guide, Unified Channel Contract, Branch PR and Test Contribution Gate, Three-Location Version Synchronization, Contributor Guide (+4 more)

### Community 43 - "Authentication Guidance Tests"
Cohesion: 0.20
Nodes (11): _policy_documents(), Path, Documentation must preserve the project's explicit auth boundaries., Translations must not revive retired yt-dlp/Bilibili or XHS defaults., Do not reintroduce QR or automatic browser-cookie login guidance., Cookie import is for MCP/legacy tools, never OpenCLI or Chrome., Saved cookies help doctor only; direct twitter commands need env vars., test_localized_readmes_keep_current_bilibili_and_xhs_routes() (+3 more)

### Community 45 - "Xiaohongshu Backend Checks"
Cohesion: 0.18
Nodes (6): _mcp_service_reachable(), Probe candidates in order; first fully-usable backend wins. If none is fully…, OpenCLI candidate. None = not installed., xiaohongshu-mcp candidate. None = service not running., Inspect saved xhs-cli cookies without invoking browser extraction., True if the xiaohongshu-mcp HTTP service answers on localhost. Any HTTP…

### Community 46 - "Project Documentation Overview"
Cohesion: 0.24
Nodes (11): Installer Doctor and Configuration Layer, Direct Upstream Tool Boundary, Agent Reach LLM Index, Direct Upstream Command Usage, Fifteen-Platform Capability Index, Zero API Fee Toolchain, Agent Reach README, BrowserAct Complex Web Extraction (+3 more)

### Community 47 - "GitHub Channel Security"
Cohesion: 0.29
Nodes (8): _explicit_github_credentials(), _gh_hosts_path(), GitHubConfigError, Path, ValueError, Raised when gh credential metadata cannot be read safely., Inspect github.com's hosts.yml entry without executing gh., _saved_github_host_configured()

### Community 48 - "Xueqiu Data Retrieval"
Cohesion: 0.20
Nodes (6): _get_json(), Any, 获取实时股票行情。 Args: symbol: 股票代码，如 SH600519（沪）、SZ000858（深）、AAPL（美）、00700（港） Returns…, 搜索股票。 Args: query: 股票代码或中文名称，如 "茅台"、"600519" limit: 最多返回条数 Returns a list of…, 获取热门股票排行。 Args: limit: 最多返回条数（上限 50） stock_type: 10=人气榜（默认），12=关注榜 Returns a…, Fetch *url* with Xueqiu session cookies and return parsed JSON.

### Community 49 - "Agent Skill Developer Tools"
Cohesion: 0.22
Nodes (10): Career and LinkedIn Reference, Jina Reader LinkedIn Fallback, GitHub Development Reference, GitHub CLI, GitHub Repository Issue PR Actions and Release Coverage, Development Tool Selection Guide, Agent Reach Chinese Skill, Agent Reach English Skill (+2 more)

### Community 50 - "Video and Podcast Retrieval"
Cohesion: 0.22
Nodes (9): Bilibili Backend Choice, Bilibili HTTP 412 Constraint, Bilibili via bili-cli and OpenCLI, Transcript Polishing, Video and Podcast Access, Whisper Transcription Fallback, Xiaoyuzhou Podcast Transcription, YouTube Subtitle Extraction (+1 more)

### Community 51 - "Troubleshooting Authentication"
Cohesion: 0.25
Nodes (9): Twitter CLI Access, Twitter Credential Boundary, Twitter Search Retry Chain, Symptom Cause and Fix Workflow, Troubleshooting Guide, Twitter Alternative Backends, Twitter Environment Authentication, Twitter Proxy Recovery (+1 more)

### Community 52 - "Reddit Channel Tests"
Cohesion: 0.22
Nodes (3): 多后端：OpenCLI > rdt-cli，没有零配置路径。, 隔离 OpenCLI 候选（None = 未安装），聚焦 rdt-cli 路径。, TestRedditChannel

### Community 53 - "CI Packaging Pipeline"
Cohesion: 0.25
Nodes (8): Cross-Version CI Pipeline, Clean Virtual Environment Smoke Install, Packaged Data File Validation, Python 3.10 Through 3.13 Test Matrix, Wheel Packaging Gate, Reproducible Development Environment, Tested Dependency Set, Ruff Mypy and Pytest Quality Checks

### Community 55 - "GitHub Channel Tests"
Cohesion: 0.43
Nodes (3): GitHubChannel, gh --version 断链时给出二进制重装处方。, TestGitHubChannel

### Community 56 - "Xiaohongshu Cookie Import"
Cohesion: 0.25
Nodes (8): _configure_xhs_cookies(), Import cookies into xiaohongshu-mcp Docker container. Accepts two formats: 1.…, The Docker branch must be able to unlink its temporary file., Failed docker cp must not leave a plaintext cookie file behind., test_xhs_docker_cookie_copy_always_removes_temporary_file(), test_xhs_docker_cookie_copy_succeeds_without_local_os_binding_error(), test_xhs_cookie_editor_json_ignores_non_xhs_domains(), test_xhs_local_fallback_refuses_target_symlink()

### Community 57 - "Exa and Reddit Search Setup"
Cohesion: 0.25
Nodes (8): Exa Search Setup Guide, Exa MCP Semantic Search, Automatic Zero-Key Search Setup, Authenticated Reddit Access Requirement, Exa Reddit Search Fallback, RDT CLI Reddit Backend, Reddit Setup Guide, Multi-Platform Research Fan-Out

### Community 58 - "Manual Cookie Export"
Cohesion: 0.32
Nodes (8): Cookie Export Guide, Doctor-Only Twitter Credential Storage, Manual Cookie-Editor Export, Manual Network Cookie Export, XiaoHongShu Session and Cookie Boundary, Credential and Browser Session Risk Boundary, User Consent for Optional Channels, Twitter Runtime Credentials and Fallback Chain

### Community 59 - "Installation and Doctor Workflow"
Cohesion: 0.25
Nodes (8): Active Backend Routing, Daily Health Monitoring, Doctor-Guided Remediation, Environment-Aware Installation, Agent Reach Installation Guide, Optional Channel Installation, Safe and Dry-Run Installation, Safe Mode and Dry Run

### Community 60 - "Localized README Content"
Cohesion: 0.29
Nodes (8): Agent Reach English README, No Crypto Affiliation Warning, Agent Reach Japanese README, Japanese Localized Agent Reach Overview, Japanese README Translation Drift, Agent Reach Korean README, Korean Localized Agent Reach Overview, Korean README Translation Drift

### Community 61 - "Twitter Cookie Configuration Tests"
Cohesion: 0.32
Nodes (5): _MemoryConfig, The source-of-truth config is always written; legacy copies are optional., Malformed Twitter cookie input must not produce a successful CLI status., test_manual_twitter_cookie_legacy_copies_are_opt_in(), test_twitter_cookie_parse_failure_exits_one()

### Community 62 - "URL Security Tests"
Cohesion: 0.39
Nodes (7): parametrize, Credential-bearing channels must reject lookalike or disguised hosts., test_credential_channels_accept_exact_hosts_and_subdomains(), test_credential_channels_reject_lookalikes_and_userinfo(), test_fixed_domain_channels_accept_subdomains_and_explicit_ports(), test_fixed_domain_channels_reject_suffix_lookalikes_and_userinfo(), test_host_matches_rejects_invalid_ports()

### Community 65 - "Xueqiu Cookie Session"
Cohesion: 0.38
Nodes (6): _ensure_cookies(), _inject_cookie_string(), _load_cookies_from_config(), Parse a 'name=value; name2=value2' string and inject into the cookie jar., Try to load Xueqiu cookies from agent-reach config file (xueqiu_cookie key)., Populate session cookies without touching browser credential stores. Priority…

### Community 66 - "Channel Evolution History"
Cohesion: 0.29
Nodes (7): LinkedIn Scraper MCP, Agent Reach Changelog, Channel Evolution History, LinkedIn MCP Channel, Upstream Failure Resilience, V2EX Zero-Configuration Channel, Xueqiu Three-Level Cookie Strategy

### Community 67 - "Xiaoyuzhou Installation"
Cohesion: 0.40
Nodes (4): _install_xiaoyuzhou_deps(), Install Xiaoyuzhou podcast transcription script., _DummyConfig, test_install_xiaoyuzhou_deps_does_not_raise_when_no_groq_key()

### Community 68 - "Social Media Retrieval Strategy"
Cohesion: 0.33
Nodes (6): Platform-Specific Retrieval Constraints, Social Platform Backend Routing, User-Controlled Authentication Boundary, Bilibili Access Strategy, Source-Specific Media Retrieval, Transcription Fallback Pipeline

### Community 69 - "Dependency Locking"
Cohesion: 0.40
Nodes (6): constraints.txt Baseline, Dependency Locking Guide, Dependency Update Validation Workflow, Dependency Validation Workflow, Reproducible Dependencies, Reproducible Dependency Baseline

### Community 70 - "Test Environment Isolation"
Cohesion: 0.40
Nodes (5): isolated_home(), isolated_xueqiu_cookie_jar(), fixture, Redirect every common home/config root before each test runs., Prevent the module-level Xueqiu session from leaking between tests.

### Community 72 - "Friend Link Specification"
Cohesion: 0.40
Nodes (5): Bilingual README Synchronization, Agent Skills Hub Friend-Link Design, Agent Skills Hub Friend Link, Scoped Change Acceptance Criteria, Agent Skills Hub Friend Link

### Community 73 - "Xueqiu Post Parsing"
Cohesion: 0.40
Nodes (4): Remove HTML tags and decode common entities., 获取雪球热门帖子。 Uses the v4 public timeline endpoint which returns posts in a `list`…, _strip_html(), test_strip_html_removes_tags_and_decodes_entities()

### Community 74 - "Search Tool Selection"
Cohesion: 0.40
Nodes (5): Exa AI Search, Exa Code Context Search, Exa Web Search, Search Tool Selection, Search Tools

### Community 75 - "Web Reading Tools"
Cohesion: 0.60
Nodes (5): Jina Reader, Web Reader Selection, RSS via feedparser, Web Reader MCP, Web Reading

### Community 76 - "Installation Security Isolation"
Cohesion: 0.40
Nodes (5): Core Installation, Workspace Directory Isolation, Human-Only Authentication Steps, Installation Security Boundaries, Update Workspace Isolation

### Community 78 - "Groq Transcription Setup"
Cohesion: 0.67
Nodes (3): Groq Whisper Setup Guide, Groq Whisper Transcription, User-Managed Groq API Key

## Knowledge Gaps
- **45 isolated node(s):** `transcribe_xiaoyuzhou.sh script`, `agent-reach`, `sync-upstream.sh script`, `PowerShell 7 Shell Priority`, `V2EX Zero-Configuration Channel` (+40 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Config` connect `Configuration Persistence Tests` to `YouTube and OpenCLI Diagnostics`, `Media Transcription Pipeline`, `Installation and MCP Configuration`, `Twitter Credential Handling`, `CLI and Browser Import`, `Configuration Command Security`, `Channel Contract Tests`, `Secure Configuration Storage`, `Doctor Health Checks`, `Channel Registry`, `Social Site Channels`, `Safe Paths and MCP Config`, `Xueqiu API Tests`, `Update Watch Workflow`, `Version Update Tests`, `Executable Probe Logic`, `Mutable Config Operations`, `Doctor Reporting`, `Agent Reach Core API`, `MCP Status Server`, `Transcription Orchestration Tests`, `Xueqiu Cookie Session`, `Xiaoyuzhou Installation`, `Test Environment Isolation`, `Transcription Provider Tests`, `Optional Feature Configuration`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **Why does `PrivatePathError` connect `Safe Paths and MCP Config` to `YouTube and OpenCLI Diagnostics`, `Installation and MCP Configuration`, `Configuration Persistence Tests`, `Reddit Backend Routing`, `Xiaohongshu Channel Tests`, `Secure Configuration Storage`, `Channel Registry`, `GitHub Channel Security`, `GitHub Channel Tests`, `Mutable Config Operations`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Why does `YouTubeChannel` connect `YouTube and OpenCLI Diagnostics` to `Media Transcription Pipeline`, `V2EX Channel`, `Bilibili Backend Routing`, `Channel Contract Tests`, `Xiaohongshu Channel Tests`, `Channel Registry`, `Social Site Channels`, `Safe Paths and MCP Config`, `Xueqiu API Tests`, `URL Host Validation`, `RSS Channel`, `YouTube Dependency Setup`, `Transcription Orchestration Tests`, `Reddit Channel Tests`, `Exa Search Channel`, `GitHub Channel Tests`, `URL Security Tests`, `LinkedIn MCP Channel`, `Transcription Provider Tests`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `Config` (e.g. with `XiaoyuzhouChannel` and `PrivatePathError`) actually correct?**
  _`Config` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 23 inferred relationships involving `YouTubeChannel` (e.g. with `Channel` and `PrivatePathError`) actually correct?**
  _`YouTubeChannel` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 15 inferred relationships involving `RedditChannel` (e.g. with `Channel` and `PrivatePathError`) actually correct?**
  _`RedditChannel` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Are the 14 inferred relationships involving `V2EXChannel` (e.g. with `Channel` and `TestBilibiliChannel`) actually correct?**
  _`V2EXChannel` has 14 INFERRED edges - model-reasoned connections that need verification._