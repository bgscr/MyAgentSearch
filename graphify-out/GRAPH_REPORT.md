# Graph Report - MyAgentSearch  (2026-11-28)

## Corpus Check
- 151 files · ~83,294 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 3, .example 1)

## Summary
- 1970 nodes · 4057 edges · 135 communities (98 shown, 37 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 322 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `984cd0da`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- opencli_status
- transcribe.py
- extract_all
- cli.py
- V2EXChannel
- xueqiu_szse_reference.py
- _install_reddit_deps
- test_p0_cli.py
- Config
- service.py
- test_stock_card_selection.py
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
- test_opencli_backend.py
- Internet Capability Router
- _github_get_with_retry
- RSSChannel
- WebChannel
- probe_command
- ConfigReadOnlyError
- json
- Agent Reach Capability Layer
- inspect_mcporter_config
- _get_json
- XiaoHongShu Backend Routing
- Agent Reach Update Guide
- xueqiu_acceptance.py
- contracts.py
- AgentReach
- analyze_time
- xueqiu_report.py
- test_auth_guidance_policy.py
- TestOrchestrator
- test_stock_xueqiu_session.py
- Agent Reach README
- GitHubChannel
- YouTubeChannel
- Agent Reach Chinese Skill
- Video and Podcast Access
- Troubleshooting Guide
- steps
- test_xueqiu_exchange_reference.py
- test_cookie_extract_perms.py
- config.py
- TestV2EXChannel
- Exa MCP Semantic Search
- Cookie Export Guide
- Agent Reach Installation Guide
- Agent Reach English README
- .test_get_topic_handles_empty_replies
- _get_json
- test_channel_contracts.py
- write_report
- _load_cookies_from_config
- dependencies.py
- LinkedInChannel
- TwitterChannel
- constraints.txt Baseline
- conftest.py
- test_transcribe.py
- Agent Skills Hub Friend-Link Design
- Channel Evolution History
- Exa AI Search
- Web Reader Selection
- Core Installation
- test_xueqiu_reference.py
- Groq Whisper Transcription
- transcribe_xiaoyuzhou.sh
- test.sh
- test_cli.py
- sync-upstream.sh
- agent-reach
- TestTranscribeChunk
- Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints
- _has_js_runtime_config
- Security Policy
- XiaoyuzhouChannel
- TestFallback
- cookie_extract.py
- 已确认事实
- xueqiu_trading_day.py
- symbols.py
- 允许 stock-card 作为受限的一方工作流
- 使用确定性 Provider 降级并冻结 Phase 1 基础设施
- 按交易所版本化交易规则并追踪行情口径
- Issue tracker: GitHub
- _configure_xhs_cookies
- ExaSearchChannel
- Agent Reach
- 以规范 JSON 表示 A 股投研卡片
- 分离来源权威性、访问类别与来源独立性
- 使用带类型证据和逐字段语义验证
- Domain Docs
- scrub_url_credentials
- xueqiu_acceptance.py
- Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？
- Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style
- Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?
- mcp_server.py
- xueqiu_exchange_reference.py
- _MemoryConfig
- _project
- triage-labels.md
- _is_newer_version
- utf8_subprocess_env
- xueqiu_sse_reference.py
- test_system_install_never_writes_unsupported_ytdlp_flag
- doctor.py
- test_xhs_docker_cookie_copy_always_removes_temporary_file
- _cmd_watch
- BrowserConfigResult
- test_browser_cookie_import_passes_explicit_platform_and_profile

## God Nodes (most connected - your core abstractions)
1. `Config` - 87 edges
2. `main()` - 61 edges
3. `Channel` - 38 edges
4. `YouTubeChannel` - 38 edges
5. `RedditChannel` - 37 edges
6. `V2EXChannel` - 37 edges
7. `XueqiuChannel` - 36 edges
8. `write_report()` - 31 edges
9. `XiaoHongShuChannel` - 28 edges
10. `FakeResponse` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Cookie and Browser Session Boundaries` --semantically_similar_to--> `Login-Backed Platform Boundaries`  [INFERRED] [semantically similar]
  README.md → agent_reach/skill/SKILL_en.md
- `Ruff Mypy and Pytest Quality Checks` --conceptually_related_to--> `Cross-Version CI Pipeline`  [INFERRED]
  CONTRIBUTING.md → .github/workflows/pytest.yml
- `Explicit Credential Handling` --semantically_similar_to--> `XiaoHongShu Authentication Boundary`  [INFERRED] [semantically similar]
  docs/cookie-export.md → agent_reach/skill/references/social.md
- `Packaged Data File Validation` --references--> `Agent Reach Chinese Skill`  [EXTRACTED]
  .github/workflows/pytest.yml → agent_reach/skill/SKILL.md
- `Twitter Environment Authentication` --semantically_similar_to--> `Twitter Credential Boundary`  [INFERRED] [semantically similar]
  docs/troubleshooting.md → agent_reach/skill/references/social.md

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

## Communities (135 total, 37 thin omitted)

### Community 0 - "opencli_status"
Cohesion: 0.13
Nodes (9): _extension_installed_on_disk(), _fetch_daemon_status(), opencli_status(), OpenCLIStatus, _unpacked_extension_files_present(), _install_opencli_deps(), test_opencli_probes_strip_deprecated_app_env_only_from_children(), test_store_install_scan_includes_edge_profiles() (+1 more)

### Community 1 - "transcribe.py"
Cohesion: 0.13
Nodes (19): _assert_safe_public_url(), chunk_audio(), compress_audio(), download_audio(), _is_private_ip(), MissingDependency, NoProviderConfigured, _probe_audio_duration() (+11 more)

### Community 2 - "extract_all"
Cohesion: 0.16
Nodes (15): configure_from_browser(), extract_all(), RecordingConfig, test_bilibili_config_reports_each_written_key(), test_browser_extraction_rejects_cookie_editor_platforms(), test_browser_extraction_requires_an_explicit_platform(), test_configure_from_browser_rejects_cookie_editor_platforms(), test_configure_requires_platform_before_reading_browser() (+7 more)

### Community 3 - "cli.py"
Cohesion: 0.06
Nodes (18): _cmd_install(), _cmd_transcribe(), _detect_environment(), _install_bili_deps(), _install_mcporter_safe(), _install_system_deps_dryrun(), _install_system_deps_safe(), _install_twitter_deps() (+10 more)

### Community 4 - "V2EXChannel"
Cohesion: 0.19
Nodes (10): V2EXChannel, test_can_handle_matches_v2ex_hosts(), test_check_ok_sets_active_backend(), test_check_warn_on_exception_clears_backend(), test_get_hot_topics_maps_node_and_truncates_content(), test_get_hot_topics_respects_limit(), test_get_topic_survives_failing_replies_fetch(), test_get_topic_unwraps_list_and_maps_replies() (+2 more)

### Community 5 - "xueqiu_szse_reference.py"
Cohesion: 0.16
Nodes (9): _display(), _NoRedirect, _project(), read_reference(), snapshot(), test_invalid_snapshots_are_rejected(), test_maps_display_fields_and_exchange_timestamp(), test_missing_compulsory_field_and_error_response_are_rejected() (+1 more)

### Community 7 - "test_p0_cli.py"
Cohesion: 0.11
Nodes (11): _cmd_configure(), test_browser_cookie_import_requires_explicit_platform(), test_browser_cookie_import_without_cookie_exits_one(), test_configure_missing_value_exits_one(), test_configure_usage_does_not_recommend_blocked_twitter_browser_import(), test_doctor_never_installs_or_updates_skill(), test_install_rejects_unknown_channel_before_side_effects(), test_missing_profile_is_clean_cli_error_without_traceback() (+3 more)

### Community 9 - "service.py"
Cohesion: 0.17
Nodes (9): build_error_envelope(), build_issue_record(), _assess_candidate(), _comparable_conflict(), _complete_quote(), _observation(), _select(), StockResearchService (+1 more)

### Community 10 - "test_stock_card_selection.py"
Cohesion: 0.26
Nodes (11): fixed(), invoke(), SyntheticQuote, test_complete_quote_and_canonical_fixture(), test_conflicting_comparable_prices_do_not_get_averaged(), test_failed_provider_returns_one_error_without_payload(), test_ineligible_quote_keeps_unselected_evidence(), test_invalid_cross_record_contract_never_emits_success() (+3 more)

### Community 11 - "RedditChannel"
Cohesion: 0.11
Nodes (20): RedditChannel, TestRedditChannel, _opencli(), test_can_handle_matches_reddit_hosts(), test_can_handle_rejects_non_reddit(), test_check_all_errors_returns_error_and_no_active_backend(), test_check_no_backend_installed_is_off(), test_check_opencli_bridge_ready_is_unverified() (+12 more)

### Community 12 - "XiaoHongShuChannel"
Cohesion: 0.05
Nodes (9): BilibiliChannel, _search_api_ok(), _mcp_service_reachable(), XiaoHongShuChannel, TestBilibiliChannel, TestXiaoHongShuChannel, fake_which(), fake_run() (+1 more)

### Community 13 - "paths.py"
Cohesion: 0.15
Nodes (9): _parse_ytdlp_version(), _install_system_deps(), atomic_write_private_text(), ensure_no_symlink_path(), get_ytdlp_config_dir(), get_ytdlp_config_path(), make_private_dir(), read_small_text_no_follow() (+1 more)

### Community 14 - "check_all"
Cohesion: 0.13
Nodes (9): check_all(), _snapshot_user_roots(), _StubChannel, test_channel_exception_credentials_are_scrubbed(), test_channel_success_message_credentials_are_scrubbed(), test_real_doctor_path_is_zero_write_and_never_runs_risky_status_commands(), test_stale_active_backend_does_not_leak_into_errored_result(), TestDoctor (+1 more)

### Community 15 - "Channel"
Cohesion: 0.13
Nodes (7): Channel, host_matches(), test_credential_channels_accept_exact_hosts_and_subdomains(), test_credential_channels_reject_lookalikes_and_userinfo(), test_fixed_domain_channels_accept_subdomains_and_explicit_ports(), test_fixed_domain_channels_reject_suffix_lookalikes_and_userinfo(), test_host_matches_rejects_invalid_ports()

### Community 16 - "test_channels.py"
Cohesion: 0.16
Nodes (6): FacebookChannel, get_channel(), InstagramChannel, OpenCLISiteChannel, TestChannelRegistry, TestOpenCLISiteChannels

### Community 17 - "quotes.py"
Cohesion: 0.11
Nodes (16): _candidate(), collect_quotes(), _failure(), _fetch(), _http_get(), read(), _name(), _NoRedirect (+8 more)

### Community 18 - "_install_skill"
Cohesion: 0.12
Nodes (8): _cmd_skill(), _install_skill(), _copy_skill_dir(), _is_english_locale(), _read_skill_markdown(), _skill_resource_name(), _uninstall_skill(), TestSkillCommand

### Community 19 - "test_private_file_writes.py"
Cohesion: 0.12
Nodes (13): _sync_xfetch_session(), test_atomic_private_text_write_preserves_old_file_on_replace_failure(), test_legacy_bird_sync_refuses_target_symlink(), test_legacy_xfetch_sync_refuses_ancestor_symlink(), test_legacy_xfetch_sync_refuses_oversized_existing_session(), test_legacy_xfetch_sync_refuses_parent_symlink(), test_legacy_xfetch_sync_refuses_target_symlink(), test_transcribe_cli_scrubs_credentials_from_errors() (+5 more)

### Community 21 - "format_xhs_result"
Cohesion: 0.13
Nodes (5): _clean_comment(), _clean_note(), format_xhs_result(), _cmd_format(), TestFormatXhsResult

### Community 22 - "Login-Backed Platform Boundaries"
Cohesion: 0.18
Nodes (7): Opt-In Legacy Credential Synchronization, Twitter CLI Backend, Twitter Advanced Setup Guide, XiaoHongShu Backend Order, Same-Domain Cookie-Editor Import, XiaoHongShu Docker MCP Backend, XiaoHongShu Setup Guide

### Community 23 - "test_stock_quote_providers.py"
Cohesion: 0.16
Nodes (17): Response, TencentQuoteProvider, XueqiuQuoteProvider, Clock, collect(), tencent_body(), test_connect_timeout_retry_redacts_exception(), test_excessive_retry_after_falls_back_to_another_provider_without_sleep() (+9 more)

### Community 24 - "XueqiuChannel"
Cohesion: 0.21
Nodes (15): XueqiuChannel, test_can_handle_matches_xueqiu_hosts(), test_check_never_reads_browser_cookie_store_implicitly(), test_check_validates_detail_quote_endpoint(), test_check_warn_on_exception(), test_check_warn_when_quote_empty(), test_get_hot_posts_tolerates_bad_data_field(), test_get_hot_posts_truncates_text_to_200_chars() (+7 more)

### Community 25 - "test_opencli_backend.py"
Cohesion: 0.26
Nodes (10): opencli_summary(), _status_with(), test_broken_node_env_gives_npm_hint(), test_daemon_not_running_parsed_correctly(), test_daemon_running_extension_connected_is_ready(), test_extension_files_on_disk_are_not_reported_as_loaded_or_ready(), test_extension_never_installed_not_ready_with_store_guide(), test_not_installed() (+2 more)

### Community 26 - "Internet Capability Router"
Cohesion: 0.14
Nodes (10): Authenticated LinkedIn Scraper Workflow, GitHub CLI Development Workflow, Exa Technical and Code Search, Social Platform Backend Routing, Bilibili Access Strategy, Transcription Fallback Pipeline, Layered Web Content Retrieval, RSS Feed Parsing (+2 more)

### Community 27 - "_github_get_with_retry"
Cohesion: 0.13
Nodes (6): _classify_github_response_error(), _classify_update_error(), _cmd_check_update(), _github_get_with_retry(), _update_error_text(), TestCheckUpdateRetry

### Community 29 - "WebChannel"
Cohesion: 0.26
Nodes (9): WebChannel, _resp(), test_can_handle_accepts_any_url(), test_check_is_ok_and_touches_no_network(), test_read_decodes_utf8_body(), test_read_prepends_https_for_schemeless_url(), test_read_preserves_existing_http_scheme(), test_read_preserves_existing_https_scheme() (+1 more)

### Community 30 - "probe_command"
Cohesion: 0.24
Nodes (12): probe_command(), reinstall_hint(), _run_once(), _make_executable(), test_broken_shebang_detected_as_broken(), test_exit_127_classified_as_broken(), test_healthy_command_returns_ok_with_output(), test_missing_command() (+4 more)

### Community 32 - "json"
Cohesion: 0.06
Nodes (52): _add_stock_card_arguments(), _cmd_doctor(), _cmd_stock_card(), _configure_logging(), _ensure_utf8_console(), main(), _parse_twitter_cookie_input(), _run_stock_card_cli() (+44 more)

### Community 33 - "Agent Reach Capability Layer"
Cohesion: 0.15
Nodes (5): Agent Reach English Overview, Agent Reach Japanese Overview, Pluggable Channels, Agent Reach Korean Overview, Pluggable Channels

### Community 34 - "inspect_mcporter_config"
Cohesion: 0.15
Nodes (16): configured_server_names(), inspect_mcporter_config(), McporterConfigError, McporterConfigInspection, _read_config_object(), _select_config_layers(), _cmd_setup(), test_ancestor_symlink_config_is_rejected() (+8 more)

### Community 35 - "_get_json"
Cohesion: 0.13
Nodes (3): _get_json(), _strip_html(), test_strip_html_removes_tags_and_decodes_entities()

### Community 36 - "XiaoHongShu Backend Routing"
Cohesion: 0.17
Nodes (7): Facebook and Instagram via OpenCLI, Social Media and Community, V2EX Public API, xhs-cli Legacy Backend, xiaohongshu-mcp Backend, XiaoHongShu via OpenCLI, Cookie-Editor Header String Export

### Community 37 - "Agent Reach Update Guide"
Cohesion: 0.18
Nodes (8): Doctor Final Verification, Backend Health Probing, Doctor Active Backend Selection, Ordered Backend Lists, Ordered Primary and Fallback Backend Routing, OpenCLI Migration Offer, Agent Reach Update Guide, Update Verification

### Community 38 - "xueqiu_acceptance.py"
Cohesion: 0.20
Nodes (13): run_cli(), sample(), save_new(), captured_card(), test_crossing_short_window_stops_remaining_cli_calls(), runner(), test_real_cli_command_selects_only_xueqiu(), test_sample_records_projected_native_evidence_without_claiming_usable_quote() (+5 more)

### Community 39 - "contracts.py"
Cohesion: 0.13
Nodes (8): _output_validator(), OutputValidationError, validate_output(), _pointer(), _require(), _timestamp(), validate_semantics(), register()

### Community 40 - "AgentReach"
Cohesion: 0.21
Nodes (3): AgentReach, eyes(), TestAgentReach

### Community 41 - "analyze_time"
Cohesion: 0.22
Nodes (9): analyze_time(), _phase(), SessionAssessment, local(), test_age_while_trading(), test_holidays_pause_and_resumption(), test_midday_pause_and_unknown_inputs(), test_post_close_fixed_price_and_quantity_have_separate_scopes() (+1 more)

### Community 42 - "xueqiu_report.py"
Cohesion: 0.25
Nodes (13): _by_symbol(), _capture_issue(), _display_value(), _entries(), _exchange_cells(), _load(), _market_issue(), _native_time_candidate() (+5 more)

### Community 43 - "test_auth_guidance_policy.py"
Cohesion: 0.20
Nodes (5): _policy_documents(), test_localized_readmes_keep_current_bilibili_and_xhs_routes(), test_twitter_operational_docs_explain_the_environment_boundary(), test_xiaohongshu_guidance_never_starts_implicit_login(), test_xiaohongshu_opencli_and_export_boundaries_are_truthful()

### Community 45 - "test_stock_xueqiu_session.py"
Cohesion: 0.12
Nodes (18): _cmd_uninstall(), _cmd_xueqiu_session(), clear_windows_token(), cookie_header(), save_windows_token(), session_configured(), _windows_token(), test_uninstall_warns_about_opt_in_legacy_credential_copies() (+10 more)

### Community 46 - "Agent Reach README"
Cohesion: 0.21
Nodes (8): Agent Reach LLM Index, Fifteen-Platform Capability Index, Agent Reach README, BrowserAct Complex Web Extraction, Current Upstream Backend Selection, Doctor Backend Selection, Ordered Primary and Fallback Backends, Safe and Dry-Run Installation Modes

### Community 47 - "GitHubChannel"
Cohesion: 0.13
Nodes (7): _explicit_github_credentials(), _gh_hosts_path(), GitHubChannel, GitHubConfigError, _saved_github_host_configured(), PrivatePathError, TestGitHubChannel

### Community 48 - "YouTubeChannel"
Cohesion: 0.21
Nodes (17): YouTubeChannel, ProbeResult, TestYouTubeChannelTranscribe, test_can_handle_matches_youtube_hosts(), test_check_does_not_prescribe_unverified_flag_when_version_is_unknown(), test_check_error_when_ytdlp_broken(), test_check_error_when_ytdlp_unrunnable(), test_check_off_when_ytdlp_missing() (+9 more)

### Community 49 - "Agent Reach Chinese Skill"
Cohesion: 0.13
Nodes (10): Clean Virtual Environment Smoke Install, Packaged Data File Validation, Career and LinkedIn Reference, Jina Reader LinkedIn Fallback, GitHub Development Reference, GitHub CLI, GitHub Repository Issue PR Actions and Release Coverage, Agent Reach Chinese Skill (+2 more)

### Community 50 - "Video and Podcast Access"
Cohesion: 0.22
Nodes (5): Bilibili via bili-cli and OpenCLI, Video and Podcast Access, Xiaoyuzhou Podcast Transcription, YouTube Subtitle Extraction, YouTube via yt-dlp

### Community 51 - "Troubleshooting Guide"
Cohesion: 0.25
Nodes (5): Twitter CLI Access, Symptom Cause and Fix Workflow, Troubleshooting Guide, Twitter Proxy Recovery, Xueqiu Cookie Recovery

### Community 52 - "steps"
Cohesion: 0.12
Nodes (20): os, python-version, jobs, test, wheel-gate, include, os, python-version (+12 more)

### Community 53 - "test_xueqiu_exchange_reference.py"
Cohesion: 0.17
Nodes (12): sample(), sample_in_slot(), test_late_result_is_not_used_even_if_worker_has_already_published(), read(), test_quantity_observation_requires_a_visible_quantity(), read(), test_records_an_independent_failure_without_losing_the_other_exchange(), test_retry_only_explicit_transient_errors() (+4 more)

### Community 54 - "test_cookie_extract_perms.py"
Cohesion: 0.24
Nodes (12): _configure_xhs_cookies(), _sync_bird_env(), _owner_only(), _owner_only_dir(), test_configure_xhs_cookies_tightens_local_fallback_file(), test_sync_bird_env_quotes_shell_metachars(), test_sync_bird_env_tightens_existing_file(), test_sync_bird_env_writes_0600() (+4 more)

### Community 55 - "config.py"
Cohesion: 0.14
Nodes (5): _atomic_write_yaml(), ConfigError, ConfigSecurityError, _reject_symlink(), tmp_config()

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

### Community 62 - "_get_json"
Cohesion: 0.20
Nodes (4): _get_json(), test_get_node_topics_falls_back_to_requested_node_name(), test_get_user_avatar_falls_back_to_normal(), test_get_user_maps_fields_and_prefers_large_avatar()

### Community 63 - "test_channel_contracts.py"
Cohesion: 0.13
Nodes (12): get_all_channels(), _fake_run_ok(), test_channel_active_backend_attribute_contract(), test_channel_active_backend_set_by_check(), test_channel_can_handle_contract(), test_channel_check_contract_with_minimal_runtime(), test_channel_registry_contract(), test_ordered_backends_contract() (+4 more)

### Community 64 - "write_report"
Cohesion: 0.17
Nodes (22): write_report(), exchange_capture(), log(), primary(), test_closed_market_result_can_display_earlier_exchange_snapshot_with_phase_label(), test_exchange_file_missing_after_failed_schedule_is_marked_uncollected(), test_exchange_report_does_not_echo_bad_display_fields_or_round_unverified_value(), test_exchange_report_rejects_mismatches() (+14 more)

### Community 65 - "_load_cookies_from_config"
Cohesion: 0.33
Nodes (3): _ensure_cookies(), _inject_cookie_string(), _load_cookies_from_config()

### Community 66 - "dependencies.py"
Cohesion: 0.12
Nodes (8): default_dependencies(), _default_hash_factory(), _default_id_factory(), QuoteProvider, QuoteProviderResult, StockResearchDependencies, UnsupportedQuoteProvider, TradingRuleSet

### Community 68 - "TwitterChannel"
Cohesion: 0.11
Nodes (20): twitter_cli_child_env(), TwitterChannel, _forbid_subprocess(), test_reddit_doctor_does_not_create_or_refresh_missing_credentials(), test_reddit_doctor_reports_stale_saved_credential_without_refresh(), test_twitter_doctor_does_not_start_cli_without_explicit_credentials(), test_twitter_doctor_still_avoids_upstream_fallback_with_saved_credentials(), test_xhs_doctor_does_not_create_or_extract_missing_cookies() (+12 more)

### Community 69 - "constraints.txt Baseline"
Cohesion: 0.40
Nodes (4): constraints.txt Baseline, Dependency Locking Guide, Dependency Update Validation Workflow, Dependency Validation Workflow

### Community 70 - "conftest.py"
Cohesion: 0.22
Nodes (4): isolated_home(), isolated_xueqiu_cookie_jar(), make_symlink(), snapshot()

### Community 71 - "test_transcribe.py"
Cohesion: 0.12
Nodes (6): bounded_audio_duration(), chunk_file(), fake_config(), TestConfigOpenAIWhisper, TestDownloadAudioSafety, TestMediaGenerationBudget

### Community 72 - "Agent Skills Hub Friend-Link Design"
Cohesion: 0.40
Nodes (4): Bilingual README Synchronization, Agent Skills Hub Friend-Link Design, Agent Skills Hub Friend Link, Agent Skills Hub Friend Link

### Community 73 - "Channel Evolution History"
Cohesion: 0.29
Nodes (5): LinkedIn Scraper MCP, Agent Reach Changelog, Channel Evolution History, LinkedIn MCP Channel, V2EX Zero-Configuration Channel

### Community 74 - "Exa AI Search"
Cohesion: 0.40
Nodes (4): Exa AI Search, Exa Code Context Search, Exa Web Search, Search Tools

### Community 75 - "Web Reader Selection"
Cohesion: 0.60
Nodes (4): Jina Reader, RSS via feedparser, Web Reader MCP, Web Reading

### Community 77 - "test_xueqiu_reference.py"
Cohesion: 0.18
Nodes (12): collect(), _fields(), main(), run_cli(), sample(), runner(), SyntheticTencent, test_all_three_compact_reference_rows_are_written_once() (+4 more)

### Community 81 - "test_cli.py"
Cohesion: 0.18
Nodes (6): name, on, pull_request, push, test_ytdlp_config_dir_matches_upstream_first_user_location(), test_ytdlp_fix_is_executable_and_idempotent()

### Community 88 - "Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Fix Issue #2 review findings for stock-card CLI, validation, schema, wheel, and constraints, Source Nodes

### Community 90 - "_has_js_runtime_config"
Cohesion: 0.33
Nodes (5): _has_js_runtime_config(), test_has_js_runtime_config_false_when_flag_absent(), test_has_js_runtime_config_missing_file_is_false(), test_has_js_runtime_config_swallows_oserror(), test_has_js_runtime_config_true_when_flag_present()

### Community 91 - "Security Policy"
Cohesion: 0.33
Nodes (3): Vulnerability Response Timeline, Security Policy, Security Vulnerability Scope

### Community 99 - "cookie_extract.py"
Cohesion: 0.15
Nodes (9): _chromium_user_data_dir(), ChromiumPaths, list_browser_profiles(), _platform_spec(), PlatformSpec, _profile_cookie_file(), _read_xfetch_session(), _require_browser_extractable() (+1 more)

### Community 100 - "已确认事实"
Cohesion: 0.05
Nodes (34): Cross-Version CI Pipeline, Python 3.10 Through 3.13 Test Matrix, Workspace Agent Instructions, PowerShell 7 Shell Priority, Agent Reach Project Guide, Unified Channel Contract, Branch PR and Test Contribution Gate, Three-Location Version Synchronization (+26 more)

### Community 102 - "xueqiu_trading_day.py"
Cohesion: 0.12
Nodes (22): capture_day(), _capture_slot(), _claim_slot(), day_plan(), main(), refresh_report(), run_probe(), test_credential_delay_preserves_on_time_references_and_skips_late_primary() (+14 more)

### Community 103 - "symbols.py"
Cohesion: 0.22
Nodes (4): StockResearchInputError, _candidate_exchange(), _is_depositary_receipt_range(), SymbolResolver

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

### Community 108 - "_configure_xhs_cookies"
Cohesion: 0.17
Nodes (11): _install_mcporter(), _docker_result(), test_mcporter_install_adds_exa_to_home_scope(), fake_run(), test_mcporter_install_does_not_treat_metadata_as_exa_server(), fake_run(), test_system_install_uses_ytdlp_first_user_config(), fake_run() (+3 more)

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

### Community 116 - "scrub_url_credentials"
Cohesion: 0.17
Nodes (8): read_utf8_text(), scrub_url_credentials(), test_browser_backend_errors_scrub_url_secrets(), test_channel_health_messages_scrub_url_secrets(), test_leaves_non_secret_urls_and_plain_text_unchanged(), test_scrubs_bare_user_password_host_diagnostics(), test_scrubs_multiple_schemes_and_fragment_tokens(), test_scrubs_userinfo_and_sensitive_query_values()

### Community 117 - "xueqiu_acceptance.py"
Cohesion: 0.26
Nodes (8): exchange_calendar(), _digest(), _numbers(), _project(), _row(), slot(), _time(), _unique_object()

### Community 118 - "Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: 分析下这个项目我怎么使用，是否可以让它查询某个A股的数据面，基本面，或者一些市场情绪，或者一些购买卖出股票时需要用来参考的各种维度数据？, Source Nodes

### Community 119 - "Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style, Source Nodes

### Community 120 - "Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?, Source Nodes

### Community 121 - "mcp_server.py"
Cohesion: 0.24
Nodes (6): create_server(), main(), _FakeServer, _install_fake_mcp(), test_mcp_status_exception_credentials_are_scrubbed(), test_mcp_status_uses_read_only_config()

### Community 122 - "xueqiu_exchange_reference.py"
Cohesion: 0.21
Nodes (6): main(), _collect(), _failure(), main(), _observe(), main()

### Community 123 - "_MemoryConfig"
Cohesion: 0.17
Nodes (5): _MemoryConfig, test_manual_twitter_cookie_legacy_copies_are_opt_in(), test_twitter_cookie_parse_failure_exits_one(), test_watch_uses_read_only_config(), __init__()

### Community 124 - "_project"
Cohesion: 0.36
Nodes (7): _project(), test_padded_suspension_code_keeps_raw_values_without_claiming_visible_quotes(), test_preserves_unknown_separately_from_zero(), test_projects_timestamp_and_preserves_raw_and_display_units(), test_rejects_a_snapshot_for_another_security(), test_rejects_invalid_fields_with_value_error(), test_rejects_negative_quantities()

### Community 127 - "utf8_subprocess_env"
Cohesion: 0.33
Nodes (4): mcporter_utf8_env_args(), utf8_subprocess_env(), test_mcporter_utf8_env_args(), test_utf8_subprocess_env_forces_python_utf8()

### Community 129 - "test_system_install_never_writes_unsupported_ytdlp_flag"
Cohesion: 0.25
Nodes (4): test_browser_cookie_import_rejects_cookie_editor_only_platforms(), test_legacy_twitter_sync_reports_only_confirmed_results(), test_system_install_never_writes_unsupported_ytdlp_flag(), fake_run()

### Community 131 - "test_xhs_docker_cookie_copy_always_removes_temporary_file"
Cohesion: 0.29
Nodes (4): test_xhs_docker_cookie_copy_always_removes_temporary_file(), fake_run(), test_xhs_docker_cookie_copy_succeeds_without_local_os_binding_error(), fake_which()

## Knowledge Gaps
- **43 isolated node(s):** `agent-reach`, `Python 3.10 Through 3.13 Test Matrix`, `PowerShell 7 Shell Priority`, `Three-Location Version Synchronization`, `Opt-In Legacy Credential Synchronization` (+38 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 717 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `XueqiuChannel` (3× useful, score=2.942363982)
- `Config` (2× useful, score=1.962914156)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Config` connect `Config` to `transcribe.py`, `doctor.py`, `cli.py`, `_cmd_watch`, `test_p0_cli.py`, `paths.py`, `check_all`, `Channel`, `ConfigReadOnlyError`, `json`, `inspect_mcporter_config`, `AgentReach`, `TestOrchestrator`, `test_stock_xueqiu_session.py`, `GitHubChannel`, `YouTubeChannel`, `config.py`, `test_channel_contracts.py`, `_load_cookies_from_config`, `TwitterChannel`, `conftest.py`, `test_transcribe.py`, `test_cli.py`, `TestTranscribeChunk`, `XiaoyuzhouChannel`, `TestFallback`, `mcp_server.py`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `Config` (e.g. with `XiaoyuzhouChannel` and `PrivatePathError`) actually correct?**
  _`Config` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `agent-reach`, `Python 3.10 Through 3.13 Test Matrix`, `PowerShell 7 Shell Priority` to the rest of the system?**
  _43 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `opencli_status` be split into smaller, more focused modules?**
  _Cohesion score 0.13157894736842105 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `json` to `test_system_install_never_writes_unsupported_ytdlp_flag`, `inspect_mcporter_config`, `cli.py`, `_cmd_watch`, `test_browser_cookie_import_passes_explicit_platform_and_profile`, `test_p0_cli.py`, `test_stock_card_selection.py`, `_MemoryConfig`, `test_stock_xueqiu_session.py`, `test_cli.py`, `_install_skill`, `format_xhs_result`, `xueqiu_exchange_reference.py`, `_github_get_with_retry`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Channel` (e.g. with `BilibiliChannel` and `ExaSearchChannel`) actually correct?**
  _`Channel` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `transcribe.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13174603174603175 - nodes in this community are weakly interconnected._