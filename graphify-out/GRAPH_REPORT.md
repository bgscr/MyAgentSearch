# Graph Report - MyAgentSearch  (2026-11-28)

## Corpus Check
- 134 files · ~72,564 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 3, .example 1)

## Summary
- 1745 nodes · 3440 edges · 115 communities (85 shown, 30 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 284 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2d7024d2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- YouTubeChannel
- transcribe.py
- cookie_extract.py
- _cmd_install
- V2EXChannel
- RedditChannel
- TestCLI
- test_p0_cli.py
- Config
- dependencies.py
- BilibiliChannel
- RedditChannel
- XiaoHongShuChannel
- paths.py
- check_all
- Channel
- test_channels.py
- quotes.py
- _install_skill
- test_private_file_writes.py
- TestXueqiuChannel
- format_xhs_result
- Login-Backed Platform Boundaries
- test_stock_quote_providers.py
- XueqiuChannel
- _MemoryConfig
- Internet Capability Router
- _cmd_watch
- RSSChannel
- WebChannel
- probe_command
- ConfigReadOnlyError
- main
- Agent Reach Capability Layer
- inspect_mcporter_config
- _cmd_stock_card
- XiaoHongShu Backend Routing
- Agent Reach Update Guide
- test_stock_card_cli.py
- contracts.py
- AgentReach
- analyze_time
- Agent Reach Project Guide
- test_auth_guidance_policy.py
- TestOrchestrator
- test_stock_card_selection.py
- Agent Reach README
- GitHubChannel
- _get_json
- Channel Evolution History
- Video and Podcast Access
- Troubleshooting Guide
- steps
- Agent Reach Chinese Skill
- test_cookie_extract_perms.py
- config.py
- TestV2EXChannel
- Exa MCP Semantic Search
- Cookie Export Guide
- Agent Reach Installation Guide
- Agent Reach English README
- .test_get_topic_handles_empty_replies
- _cmd_configure
- mcp_server.py
- XiaoyuzhouChannel
- _load_cookies_from_config
- QuoteProviderResult
- LinkedInChannel
- Social Platform Backend Routing
- constraints.txt Baseline
- conftest.py
- test_transcribe.py
- Agent Skills Hub Friend-Link Design
- test_system_install_never_writes_unsupported_ytdlp_flag
- Exa AI Search
- Web Reader Selection
- Core Installation
- test_url_security.py
- Groq Whisper Transcription
- transcribe_xiaoyuzhou.sh
- test.sh
- test_cli.py
- sync-upstream.sh
- agent-reach
- TestTranscribeChunk
- Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints
- _get_json
- TestFallback
- test_browser_cookie_import_passes_explicit_platform_and_profile
- _install_xiaoyuzhou_deps
- 已确认事实
- 允许 stock-card 作为受限的一方工作流
- 使用确定性 Provider 降级并冻结 Phase 1 基础设施
- 按交易所版本化交易规则并追踪行情口径
- Issue tracker: GitHub
- _docker_result
- Agent Reach
- 以规范 JSON 表示 A 股投研卡片
- 分离来源权威性、访问类别与来源独立性
- 使用带类型证据和逐字段语义验证
- Domain Docs
- Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？
- Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style
- Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?
- triage-labels.md

## God Nodes (most connected - your core abstractions)
1. `Config` - 85 edges
2. `main()` - 60 edges
3. `YouTubeChannel` - 38 edges
4. `Channel` - 38 edges
5. `RedditChannel` - 37 edges
6. `V2EXChannel` - 37 edges
7. `XueqiuChannel` - 36 edges
8. `XiaoHongShuChannel` - 28 edges
9. `FakeResponse` - 28 edges
10. `ProbeResult` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Cookie and Browser Session Boundaries` --semantically_similar_to--> `Login-Backed Platform Boundaries`  [INFERRED] [semantically similar]
  README.md → agent_reach/skill/SKILL_en.md
- `Explicit Credential Handling` --semantically_similar_to--> `XiaoHongShu Authentication Boundary`  [INFERRED] [semantically similar]
  docs/cookie-export.md → agent_reach/skill/references/social.md
- `LinkedIn Scraper MCP` --semantically_similar_to--> `LinkedIn MCP Channel`  [INFERRED] [semantically similar]
  agent_reach/skill/references/career.md → CHANGELOG.md
- `Twitter Environment Authentication` --semantically_similar_to--> `Twitter Credential Boundary`  [INFERRED] [semantically similar]
  docs/troubleshooting.md → agent_reach/skill/references/social.md
- `Packaged Data File Validation` --references--> `Agent Reach Chinese Skill`  [EXTRACTED]
  .github/workflows/pytest.yml → agent_reach/skill/SKILL.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Broad Multi-Platform Research Flow** — agent_reach_skill_skill_broad_research_multi_platform_synthesis, agent_reach_skill_references_search_exa_technical_search, agent_reach_skill_references_social_social_platform_backend_routing, agent_reach_skill_references_video_source_specific_media_retrieval [EXTRACTED 1.00]
- **Localized Agent Reach Overviews** — docs_readme_en_agent_reach_overview, docs_readme_ja_agent_reach_overview, docs_readme_ko_agent_reach_overview [EXTRACTED 1.00]
- **Backend Routing Lifecycle** — agent_reach_skill_references_social_xiaohongshu_backend_routing, docs_install_active_backend_routing, docs_readme_en_ordered_backend_lists, docs_readme_en_backend_health_probing, docs_update_backend_coexistence [INFERRED 0.85]
- **Capability Layer and Backend Routing** — claude_capability_layer, readme_internet_capability_layer, readme_ordered_backend_routing, agent_reach_skill_skill_internet_capability_router [INFERRED 0.95]
- **Credential and Browser Session Safety Boundaries** — readme_authentication_boundaries, agent_reach_guides_setup_twitter_explicit_runtime_credentials, agent_reach_guides_setup_xiaohongshu_login_boundary, agent_reach_skill_skill_en_auth_boundaries [INFERRED 0.95]
- **Credential and Session Safety Flow** — docs_install_credential_risk_boundary, docs_cookie_export_manual_cookie_editor_export, docs_cookie_export_doctor_only_twitter_credentials, docs_cookie_export_xiaohongshu_session_boundary, docs_troubleshooting_twitter_runtime_credentials_and_fallbacks [INFERRED 0.95]
- **Development Quality and Packaging Gates** — constraints_reproducible_environment, contributing_quality_checks, claude_contribution_gate, _github_workflows_pytest_wheel_gate [INFERRED 0.95]
- **Explicit User-Controlled Authentication** — agent_reach_skill_references_social_xiaohongshu_authentication_boundary, docs_cookie_export_explicit_credential_handling, docs_install_human_only_authentication_steps, docs_readme_en_local_cookie_privacy [INFERRED 0.95]
- **Install Operate and Update Lifecycle** — docs_install_environment_aware_installation, docs_install_doctor_final_verification, docs_readme_en_doctor_active_backend, docs_update_conservative_upstream_refresh, docs_update_update_verification [INFERRED 0.95]

## Communities (115 total, 30 thin omitted)

### Community 0 - "YouTubeChannel"
Cohesion: 0.07
Nodes (41): _extension_installed_on_disk(), _fetch_daemon_status(), opencli_status(), opencli_summary(), OpenCLIStatus, _unpacked_extension_files_present(), _has_js_runtime_config(), YouTubeChannel (+33 more)

### Community 1 - "transcribe.py"
Cohesion: 0.13
Nodes (19): _assert_safe_public_url(), chunk_audio(), compress_audio(), download_audio(), _is_private_ip(), MissingDependency, NoProviderConfigured, _probe_audio_duration() (+11 more)

### Community 2 - "cookie_extract.py"
Cohesion: 0.06
Nodes (32): BrowserConfigResult, _chromium_user_data_dir(), ChromiumPaths, configure_from_browser(), extract_all(), list_browser_profiles(), _platform_spec(), PlatformSpec (+24 more)

### Community 3 - "_cmd_install"
Cohesion: 0.06
Nodes (20): _cmd_format(), _cmd_install(), _cmd_transcribe(), _configure_logging(), _detect_environment(), _ensure_utf8_console(), _install_bili_deps(), _install_mcporter_safe() (+12 more)

### Community 4 - "V2EXChannel"
Cohesion: 0.19
Nodes (10): V2EXChannel, test_can_handle_matches_v2ex_hosts(), test_check_ok_sets_active_backend(), test_check_warn_on_exception_clears_backend(), test_get_hot_topics_maps_node_and_truncates_content(), test_get_hot_topics_respects_limit(), test_get_topic_survives_failing_replies_fetch(), test_get_topic_unwraps_list_and_maps_replies() (+2 more)

### Community 5 - "RedditChannel"
Cohesion: 0.06
Nodes (32): get_all_channels(), twitter_cli_child_env(), TwitterChannel, _fake_run_ok(), test_channel_active_backend_attribute_contract(), test_channel_active_backend_set_by_check(), test_channel_can_handle_contract(), test_channel_check_contract_with_minimal_runtime() (+24 more)

### Community 7 - "test_p0_cli.py"
Cohesion: 0.13
Nodes (7): test_browser_cookie_import_requires_explicit_platform(), test_browser_cookie_import_without_cookie_exits_one(), test_configure_missing_value_exits_one(), test_doctor_never_installs_or_updates_skill(), test_install_rejects_unknown_channel_before_side_effects(), test_profile_rejects_unsupported_browser_before_cookie_backend(), test_update_guide_preserves_ytdlp_default_extra()

### Community 8 - "Config"
Cohesion: 0.09
Nodes (3): Config, TestConfig, tmp_config()

### Community 9 - "dependencies.py"
Cohesion: 0.11
Nodes (13): build_issue_record(), default_dependencies(), _default_hash_factory(), _default_id_factory(), QuoteProvider, StockResearchDependencies, _assess_candidate(), _comparable_conflict() (+5 more)

### Community 10 - "BilibiliChannel"
Cohesion: 0.14
Nodes (3): BilibiliChannel, _search_api_ok(), TestBilibiliChannel

### Community 11 - "RedditChannel"
Cohesion: 0.11
Nodes (20): RedditChannel, TestRedditChannel, _opencli(), test_can_handle_matches_reddit_hosts(), test_can_handle_rejects_non_reddit(), test_check_all_errors_returns_error_and_no_active_backend(), test_check_no_backend_installed_is_off(), test_check_opencli_bridge_ready_is_unverified() (+12 more)

### Community 12 - "XiaoHongShuChannel"
Cohesion: 0.09
Nodes (6): _mcp_service_reachable(), XiaoHongShuChannel, TestXiaoHongShuChannel, fake_which(), fake_run(), TestYouTubeChannel

### Community 13 - "paths.py"
Cohesion: 0.14
Nodes (10): _parse_ytdlp_version(), _install_system_deps(), atomic_write_private_text(), ensure_no_symlink_path(), get_ytdlp_config_dir(), get_ytdlp_config_path(), make_private_dir(), read_small_text_no_follow() (+2 more)

### Community 14 - "check_all"
Cohesion: 0.10
Nodes (11): check_all(), format_report(), _name_msg(), _snapshot_user_roots(), _StubChannel, test_channel_exception_credentials_are_scrubbed(), test_channel_success_message_credentials_are_scrubbed(), test_real_doctor_path_is_zero_write_and_never_runs_risky_status_commands() (+3 more)

### Community 15 - "Channel"
Cohesion: 0.16
Nodes (3): Channel, PrivatePathError, host_matches()

### Community 16 - "test_channels.py"
Cohesion: 0.16
Nodes (6): FacebookChannel, get_channel(), InstagramChannel, OpenCLISiteChannel, TestChannelRegistry, TestOpenCLISiteChannels

### Community 17 - "quotes.py"
Cohesion: 0.10
Nodes (16): _candidate(), collect_quotes(), _configured_cookie(), _failure(), _fetch(), _http_get(), read(), _name() (+8 more)

### Community 18 - "_install_skill"
Cohesion: 0.12
Nodes (8): _cmd_skill(), _install_skill(), _copy_skill_dir(), _is_english_locale(), _read_skill_markdown(), _skill_resource_name(), _uninstall_skill(), TestSkillCommand

### Community 19 - "test_private_file_writes.py"
Cohesion: 0.09
Nodes (17): _configure_xhs_cookies(), _sync_xfetch_session(), test_atomic_private_text_write_is_0600(), test_atomic_private_text_write_preserves_old_file_on_replace_failure(), test_legacy_bird_sync_refuses_target_symlink(), test_legacy_xfetch_sync_refuses_ancestor_symlink(), test_legacy_xfetch_sync_refuses_oversized_existing_session(), test_legacy_xfetch_sync_refuses_parent_symlink() (+9 more)

### Community 21 - "format_xhs_result"
Cohesion: 0.15
Nodes (4): _clean_comment(), _clean_note(), format_xhs_result(), TestFormatXhsResult

### Community 22 - "Login-Backed Platform Boundaries"
Cohesion: 0.12
Nodes (10): Opt-In Legacy Credential Synchronization, Twitter CLI Backend, Twitter Advanced Setup Guide, XiaoHongShu Backend Order, Same-Domain Cookie-Editor Import, XiaoHongShu Docker MCP Backend, XiaoHongShu Setup Guide, Vulnerability Response Timeline (+2 more)

### Community 23 - "test_stock_quote_providers.py"
Cohesion: 0.16
Nodes (18): Response, TencentQuoteProvider, XueqiuQuoteProvider, Clock, collect(), tencent_body(), test_connect_timeout_retry_redacts_exception(), test_excessive_retry_after_falls_back_to_another_provider_without_sleep() (+10 more)

### Community 24 - "XueqiuChannel"
Cohesion: 0.21
Nodes (15): XueqiuChannel, test_can_handle_matches_xueqiu_hosts(), test_check_never_reads_browser_cookie_store_implicitly(), test_check_validates_detail_quote_endpoint(), test_check_warn_on_exception(), test_check_warn_when_quote_empty(), test_get_hot_posts_tolerates_bad_data_field(), test_get_hot_posts_truncates_text_to_200_chars() (+7 more)

### Community 25 - "_MemoryConfig"
Cohesion: 0.20
Nodes (4): _MemoryConfig, test_twitter_cookie_parse_failure_exits_one(), test_watch_uses_read_only_config(), __init__()

### Community 26 - "Internet Capability Router"
Cohesion: 0.16
Nodes (10): Authenticated LinkedIn Scraper Workflow, GitHub CLI Development Workflow, Exa Technical and Code Search, Layered Web Content Retrieval, RSS Feed Parsing, English Agent Reach Capability Router, Internet Capability Router, Internet Capability Router (+2 more)

### Community 27 - "_cmd_watch"
Cohesion: 0.07
Nodes (10): _classify_github_response_error(), _classify_update_error(), _cmd_check_update(), _cmd_watch(), _github_get_with_retry(), _is_newer_version(), _update_error_text(), TestCheckUpdateRetry (+2 more)

### Community 29 - "WebChannel"
Cohesion: 0.28
Nodes (9): WebChannel, _resp(), test_can_handle_accepts_any_url(), test_check_is_ok_and_touches_no_network(), test_read_decodes_utf8_body(), test_read_prepends_https_for_schemeless_url(), test_read_preserves_existing_http_scheme(), test_read_preserves_existing_https_scheme() (+1 more)

### Community 30 - "probe_command"
Cohesion: 0.14
Nodes (16): probe_command(), reinstall_hint(), _run_once(), mcporter_utf8_env_args(), utf8_subprocess_env(), _make_executable(), test_broken_shebang_detected_as_broken(), test_exit_127_classified_as_broken() (+8 more)

### Community 32 - "main"
Cohesion: 0.21
Nodes (25): main(), _fixed_dependencies(), test_all_stock_card_parse_errors_share_one_json_contract(), test_error_envelope_uses_injected_id_source(), test_exchange_prefixes_are_case_insensitive(), test_explicit_json_format_emits_exactly_one_document(), test_frozen_a_share_candidate_ranges_are_accepted(), test_invalid_canonical_output_returns_validation_error() (+17 more)

### Community 33 - "Agent Reach Capability Layer"
Cohesion: 0.15
Nodes (5): Agent Reach English Overview, Agent Reach Japanese Overview, Pluggable Channels, Agent Reach Korean Overview, Pluggable Channels

### Community 34 - "inspect_mcporter_config"
Cohesion: 0.10
Nodes (21): ExaSearchChannel, configured_server_names(), inspect_mcporter_config(), McporterConfigError, McporterConfigInspection, _read_config_object(), _select_config_layers(), _cmd_setup() (+13 more)

### Community 35 - "_cmd_stock_card"
Cohesion: 0.13
Nodes (6): _add_stock_card_arguments(), _cmd_doctor(), _cmd_stock_card(), _run_stock_card_cli(), _StockCardArgumentParser, test_doctor_leaves_sandbox_home_unchanged()

### Community 36 - "XiaoHongShu Backend Routing"
Cohesion: 0.17
Nodes (7): Facebook and Instagram via OpenCLI, Social Media and Community, V2EX Public API, xhs-cli Legacy Backend, xiaohongshu-mcp Backend, XiaoHongShu via OpenCLI, Cookie-Editor Header String Export

### Community 37 - "Agent Reach Update Guide"
Cohesion: 0.18
Nodes (8): Doctor Final Verification, Backend Health Probing, Doctor Active Backend Selection, Ordered Backend Lists, Ordered Primary and Fallback Backend Routing, OpenCLI Migration Offer, Agent Reach Update Guide, Update Verification

### Community 38 - "test_stock_card_cli.py"
Cohesion: 0.20
Nodes (17): _fixed_stock_card(), test_schema_accepts_supported_rfc3339_offsets(), test_schema_rejects_available_name_in_phase1_unavailable_fixture(), test_schema_rejects_complete_overall_status_for_unavailable_quote(), test_schema_rejects_derived_identity_without_derivation_refs(), test_schema_rejects_invalid_input_symbol_from_fixed_fixture(), test_schema_rejects_non_a_share_exchange_from_fixed_fixture(), test_schema_rejects_non_a_share_security_type_from_fixed_fixture() (+9 more)

### Community 39 - "contracts.py"
Cohesion: 0.08
Nodes (14): build_error_envelope(), _output_validator(), OutputValidationError, validate_output(), StockResearchInputError, _complete_quote(), _candidate_exchange(), _is_depositary_receipt_range() (+6 more)

### Community 40 - "AgentReach"
Cohesion: 0.21
Nodes (3): AgentReach, eyes(), TestAgentReach

### Community 41 - "analyze_time"
Cohesion: 0.18
Nodes (10): analyze_time(), exchange_calendar(), _phase(), SessionAssessment, local(), test_age_while_trading(), test_holidays_pause_and_resumption(), test_midday_pause_and_unknown_inputs() (+2 more)

### Community 42 - "Agent Reach Project Guide"
Cohesion: 0.18
Nodes (9): Workspace Agent Instructions, PowerShell 7 Shell Priority, Agent Reach Project Guide, Unified Channel Contract, Branch PR and Test Contribution Gate, Three-Location Version Synchronization, Contributor Guide, New Channel Contribution Workflow (+1 more)

### Community 43 - "test_auth_guidance_policy.py"
Cohesion: 0.20
Nodes (5): _policy_documents(), test_localized_readmes_keep_current_bilibili_and_xhs_routes(), test_twitter_operational_docs_explain_the_environment_boundary(), test_xiaohongshu_guidance_never_starts_implicit_login(), test_xiaohongshu_opencli_and_export_boundaries_are_truthful()

### Community 45 - "test_stock_card_selection.py"
Cohesion: 0.22
Nodes (11): fixed(), invoke(), SyntheticQuote, test_complete_quote_and_canonical_fixture(), test_conflicting_comparable_prices_do_not_get_averaged(), test_failed_provider_returns_one_error_without_payload(), test_ineligible_quote_keeps_unselected_evidence(), test_invalid_cross_record_contract_never_emits_success() (+3 more)

### Community 46 - "Agent Reach README"
Cohesion: 0.24
Nodes (6): Agent Reach LLM Index, Fifteen-Platform Capability Index, Agent Reach README, BrowserAct Complex Web Extraction, Current Upstream Backend Selection, Safe and Dry-Run Installation Modes

### Community 47 - "GitHubChannel"
Cohesion: 0.14
Nodes (6): _explicit_github_credentials(), _gh_hosts_path(), GitHubChannel, GitHubConfigError, _saved_github_host_configured(), TestGitHubChannel

### Community 48 - "_get_json"
Cohesion: 0.13
Nodes (3): _get_json(), _strip_html(), test_strip_html_removes_tags_and_decodes_entities()

### Community 49 - "Channel Evolution History"
Cohesion: 0.14
Nodes (11): Career and LinkedIn Reference, Jina Reader LinkedIn Fallback, LinkedIn Scraper MCP, GitHub Development Reference, GitHub CLI, GitHub Repository Issue PR Actions and Release Coverage, Agent Reach English Skill, Agent Reach Changelog (+3 more)

### Community 50 - "Video and Podcast Access"
Cohesion: 0.22
Nodes (5): Bilibili via bili-cli and OpenCLI, Video and Podcast Access, Xiaoyuzhou Podcast Transcription, YouTube Subtitle Extraction, YouTube via yt-dlp

### Community 51 - "Troubleshooting Guide"
Cohesion: 0.25
Nodes (5): Twitter CLI Access, Symptom Cause and Fix Workflow, Troubleshooting Guide, Twitter Proxy Recovery, Xueqiu Cookie Recovery

### Community 52 - "steps"
Cohesion: 0.16
Nodes (16): jobs, test, wheel-gate, python-version, name, run, uses, with (+8 more)

### Community 53 - "Agent Reach Chinese Skill"
Cohesion: 0.18
Nodes (7): Cross-Version CI Pipeline, Clean Virtual Environment Smoke Install, Packaged Data File Validation, Python 3.10 Through 3.13 Test Matrix, Agent Reach Chinese Skill, Tested Dependency Set, Ruff Mypy and Pytest Quality Checks

### Community 54 - "test_cookie_extract_perms.py"
Cohesion: 0.36
Nodes (9): _sync_bird_env(), _owner_only(), _owner_only_dir(), test_configure_xhs_cookies_tightens_local_fallback_file(), test_sync_bird_env_quotes_shell_metachars(), test_sync_bird_env_tightens_existing_file(), test_sync_bird_env_writes_0600(), test_sync_xfetch_session_tightens_existing_file() (+1 more)

### Community 55 - "config.py"
Cohesion: 0.24
Nodes (4): _atomic_write_yaml(), ConfigError, ConfigSecurityError, _reject_symlink()

### Community 57 - "Exa MCP Semantic Search"
Cohesion: 0.25
Nodes (6): Exa Search Setup Guide, Exa MCP Semantic Search, Exa Reddit Search Fallback, RDT CLI Reddit Backend, Reddit Setup Guide, Multi-Platform Research Fan-Out

### Community 58 - "Cookie Export Guide"
Cohesion: 0.32
Nodes (4): Cookie Export Guide, Manual Cookie-Editor Export, Manual Network Cookie Export, Twitter Runtime Credentials and Fallback Chain

### Community 59 - "Agent Reach Installation Guide"
Cohesion: 0.25
Nodes (7): Daily Health Monitoring, Doctor-Guided Remediation, Environment-Aware Installation, Agent Reach Installation Guide, Optional Channel Installation, Safe and Dry-Run Installation, Safe Mode and Dry Run

### Community 60 - "Agent Reach English README"
Cohesion: 0.29
Nodes (5): Agent Reach English README, Agent Reach Japanese README, Japanese Localized Agent Reach Overview, Agent Reach Korean README, Korean Localized Agent Reach Overview

### Community 62 - "_cmd_configure"
Cohesion: 0.20
Nodes (7): _cmd_configure(), test_browser_cookie_import_rejects_cookie_editor_only_platforms(), test_configure_usage_does_not_recommend_blocked_twitter_browser_import(), test_legacy_twitter_sync_reports_only_confirmed_results(), test_manual_twitter_cookie_legacy_copies_are_opt_in(), test_missing_profile_is_clean_cli_error_without_traceback(), test_twitter_configure_never_runs_upstream_browser_fallback()

### Community 63 - "mcp_server.py"
Cohesion: 0.24
Nodes (6): create_server(), main(), _FakeServer, _install_fake_mcp(), test_mcp_status_exception_credentials_are_scrubbed(), test_mcp_status_uses_read_only_config()

### Community 65 - "_load_cookies_from_config"
Cohesion: 0.38
Nodes (3): _ensure_cookies(), _inject_cookie_string(), _load_cookies_from_config()

### Community 68 - "Social Platform Backend Routing"
Cohesion: 0.33
Nodes (3): Social Platform Backend Routing, Bilibili Access Strategy, Transcription Fallback Pipeline

### Community 69 - "constraints.txt Baseline"
Cohesion: 0.40
Nodes (4): constraints.txt Baseline, Dependency Locking Guide, Dependency Update Validation Workflow, Dependency Validation Workflow

### Community 70 - "conftest.py"
Cohesion: 0.24
Nodes (3): isolated_home(), isolated_xueqiu_cookie_jar(), make_symlink()

### Community 71 - "test_transcribe.py"
Cohesion: 0.12
Nodes (6): bounded_audio_duration(), chunk_file(), fake_config(), TestConfigOpenAIWhisper, TestDownloadAudioSafety, TestMediaGenerationBudget

### Community 72 - "Agent Skills Hub Friend-Link Design"
Cohesion: 0.40
Nodes (4): Bilingual README Synchronization, Agent Skills Hub Friend-Link Design, Agent Skills Hub Friend Link, Agent Skills Hub Friend Link

### Community 73 - "test_system_install_never_writes_unsupported_ytdlp_flag"
Cohesion: 0.25
Nodes (4): test_system_install_never_writes_unsupported_ytdlp_flag(), test_xhs_docker_cookie_copy_always_removes_temporary_file(), fake_run(), fake_which()

### Community 74 - "Exa AI Search"
Cohesion: 0.40
Nodes (4): Exa AI Search, Exa Code Context Search, Exa Web Search, Search Tools

### Community 75 - "Web Reader Selection"
Cohesion: 0.60
Nodes (4): Jina Reader, RSS via feedparser, Web Reader MCP, Web Reading

### Community 77 - "test_url_security.py"
Cohesion: 0.23
Nodes (6): domain_matches(), test_credential_channels_accept_exact_hosts_and_subdomains(), test_credential_channels_reject_lookalikes_and_userinfo(), test_fixed_domain_channels_accept_subdomains_and_explicit_ports(), test_fixed_domain_channels_reject_suffix_lookalikes_and_userinfo(), test_host_matches_rejects_invalid_ports()

### Community 81 - "test_cli.py"
Cohesion: 0.17
Nodes (5): name, on, pull_request, push, test_ytdlp_fix_is_executable_and_idempotent()

### Community 88 - "Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints, Source Nodes

### Community 90 - "_get_json"
Cohesion: 0.20
Nodes (4): _get_json(), test_get_node_topics_falls_back_to_requested_node_name(), test_get_user_avatar_falls_back_to_normal(), test_get_user_maps_fields_and_prefers_large_avatar()

### Community 99 - "_install_xiaoyuzhou_deps"
Cohesion: 0.40
Nodes (3): _install_xiaoyuzhou_deps(), _DummyConfig, test_install_xiaoyuzhou_deps_does_not_raise_when_no_groq_key()

### Community 100 - "已确认事实"
Cohesion: 0.11
Nodes (15): 公开行情默认使用腾讯财经，雪球保留独立验收入口, Phase 1 A 股行情纵切事实核验, 交易日、交易阶段与停牌, 仓库中的候选真实 QuoteProvider, 对已冻结 Phase 1 验收契约的约束, 已确认事实, 建议固定的交易时段 rule set 元数据, 盘后固定价格交易 (+7 more)

### Community 104 - "允许 stock-card 作为受限的一方工作流"
Cohesion: 0.29
Nodes (6): 允许 stock-card 作为受限的一方工作流, 决定, 后果, 背景, 被拒绝的方案, 边界

### Community 105 - "使用确定性 Provider 降级并冻结 Phase 1 基础设施"
Cohesion: 0.29
Nodes (6): 使用确定性 Provider 降级并冻结 Phase 1 基础设施, 决定, 后果, 背景, 被拒绝的方案, 边界

### Community 106 - "按交易所版本化交易规则并追踪行情口径"
Cohesion: 0.29
Nodes (6): 决定, 后果, 按交易所版本化交易规则并追踪行情口径, 背景, 被拒绝的方案, 边界

### Community 107 - "Issue tracker: GitHub"
Cohesion: 0.29
Nodes (6): Conventions, Issue tracker: GitHub, Pull requests as a triage surface, Wayfinding operations, When a skill says "fetch the relevant ticket", When a skill says "publish to the issue tracker"

### Community 108 - "_docker_result"
Cohesion: 0.15
Nodes (12): _docker_result(), test_mcporter_install_adds_exa_to_home_scope(), fake_run(), test_mcporter_install_does_not_treat_metadata_as_exa_server(), fake_run(), fake_run(), test_system_install_uses_ytdlp_first_user_config(), fake_run() (+4 more)

### Community 110 - "Agent Reach"
Cohesion: 0.33
Nodes (5): Acquisition Language, Agent Reach, Delivery Language, Language, Source Language

### Community 111 - "以规范 JSON 表示 A 股投研卡片"
Cohesion: 0.33
Nodes (5): 以规范 JSON 表示 A 股投研卡片, 决定, 后果, 背景, 被拒绝的方案

### Community 112 - "分离来源权威性、访问类别与来源独立性"
Cohesion: 0.33
Nodes (5): 决定, 分离来源权威性、访问类别与来源独立性, 后果, 背景, 被拒绝的方案

### Community 113 - "使用带类型证据和逐字段语义验证"
Cohesion: 0.33
Nodes (5): 使用带类型证据和逐字段语义验证, 决定, 后果, 背景, 被拒绝的方案

### Community 114 - "Domain Docs"
Cohesion: 0.33
Nodes (5): Before exploring, read these, Domain Docs, File structure, Flag ADR conflicts, Use the glossary's vocabulary

### Community 118 - "Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？, Source Nodes

### Community 119 - "Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style, Source Nodes

### Community 120 - "Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?, Source Nodes

## Knowledge Gaps
- **43 isolated node(s):** `agent-reach`, `Opt-In Legacy Credential Synchronization`, `XiaoHongShu Docker MCP Backend`, `Vulnerability Response Timeline`, `Twitter Advanced Setup Guide` (+38 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 663 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `XueqiuChannel` (3× useful, score=2.942363982)
- `Config` (2× useful, score=1.962914156)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Config` connect `Config` to `YouTubeChannel`, `transcribe.py`, `_cmd_install`, `RedditChannel`, `check_all`, `Channel`, `quotes.py`, `_cmd_watch`, `ConfigReadOnlyError`, `inspect_mcporter_config`, `_cmd_stock_card`, `AgentReach`, `TestOrchestrator`, `config.py`, `_cmd_configure`, `mcp_server.py`, `XiaoyuzhouChannel`, `_load_cookies_from_config`, `conftest.py`, `test_transcribe.py`, `test_cli.py`, `TestTranscribeChunk`, `TestFallback`, `_install_xiaoyuzhou_deps`?**
  _High betweenness centrality (0.180) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Config` (e.g. with `XiaoyuzhouChannel` and `PrivatePathError`) actually correct?**
  _`Config` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-reach`, `Opt-In Legacy Credential Synchronization`, `XiaoHongShu Docker MCP Backend` to the rest of the system?**
  _43 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `YouTubeChannel` be split into smaller, more focused modules?**
  _Cohesion score 0.06512890094979647 - nodes in this community are weakly interconnected._
- **Why does `YouTubeChannel` connect `YouTubeChannel` to `RedditChannel`, `test_transcribe.py`, `XiaoHongShuChannel`, `paths.py`, `TestOrchestrator`, `Channel`, `test_channels.py`, `test_url_security.py`, `TestTranscribeChunk`, `TestFallback`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `YouTubeChannel` (e.g. with `Channel` and `PrivatePathError`) actually correct?**
  _`YouTubeChannel` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `transcribe.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13174603174603175 - nodes in this community are weakly interconnected._