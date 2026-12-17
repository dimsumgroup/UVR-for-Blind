/* UVR for Blind — Accessible Web UI Client (Traditional Chinese default + English toggle)
 * Zero floating popups; full Tab & macOS VoiceOver live-region announcements.
 */
(() => {
  "use strict";

  const I18N = {
    "zh-Hant": {
      page_title: "UVR for Blind — 無障礙音軌分離工具",
      skip_to_main: "跳至主要內容",
      device_detecting: "運算裝置：偵測中…",
      device_label: "運算裝置：{label}",
      language_label: "介面語言",
      high_contrast_toggle: "高對比模式",
      quit_app: "結束程式",
      quit_confirm_prompt: "確定要關閉 UVR for Blind 背景伺服器嗎？",
      quit_confirm_yes: "確認結束",
      cancel: "取消",
      nav_label: "主要功能",
      nav_separate: "音軌分離",
      nav_results: "成品播放與混音",
      nav_download: "下載中心",
      nav_tools: "音訊工具",
      nav_settings: "設定與說明",
      heading_separate: "音軌分離與集成",
      legend_inputs: "1. 選擇輸入音訊檔案",
      inputs_hint: "支援 WAV、FLAC、MP3、OGG、AIFF 等格式。在 macOS 上建議使用「從 Finder 選擇音訊檔案」，不需複製大檔。",
      btn_pick_files: "從 Finder 選擇音訊檔案",
      btn_upload_files: "瀏覽並上傳檔案（備用）",
      btn_clear_inputs: "清空清單",
      manual_input_label: "或手動貼上檔案／資料夾路徑",
      btn_add_path: "加入路徑",
      input_list_heading: "已加入的音訊清單（{count} 個檔案）",
      input_list_empty: "尚未加入任何音訊檔案。",
      btn_remove_item: "移除 {name}",
      legend_output: "2. 輸出資料夾與格式",
      export_path_label: "輸出資料夾路徑",
      btn_apply: "套用",
      btn_pick_folder: "從 Finder 選擇資料夾",
      btn_open_folder: "開啟資料夾",
      opt_save_to_input: "直接將成品儲存在輸入檔案所在的資料夾",
      save_format_label: "輸出格式",
      wav_type_label: "WAV 位元深度",
      mp3_bitrate_label: "MP3 位元率",
      format_hint: "WAV 與 FLAC 不需要安裝 ffmpeg 即可直接輸出；僅 MP3 輸出需要 ffmpeg。",
      legend_method: "3. 選擇分離模式與模型",
      method_label: "處理模式",
      model_label: "模型選擇",
      btn_refresh: "重新整理",
      choose_model: "請選擇模型",
      no_models_hint: "目前這個模式尚未安裝任何模型，請先到「下載中心」下載模型。",
      btn_go_download: "前往下載中心",
      ensemble_stem_label: "集成主音軌配對",
      ensemble_algo_label: "集成演算法",
      ensemble_models_legend: "勾選要集成的模型（至少選擇 2 個）",
      ensemble_empty: "尚未安裝任何可用於集成的模型，請先到「下載中心」下載至少 2 個模型。",
      opt_gpu: "使用 GPU / Apple Silicon (MPS) 加速",
      opt_primary_only: "僅輸出主音軌",
      opt_secondary_only: "僅輸出副音軌",
      opt_normalize: "套用音量正規化",
      advanced_summary: "進階模型參數（選填）",
      opt_sample_mode: "啟用試聽片段模式",
      sample_seconds_label: "試聽秒數",
      opt_tta: "啟用 TTA（更高品質但較慢）",
      mdx_segment_label: "MDX 區段大小",
      mdx_overlap_label: "MDX 重疊率",
      batch_size_label: "批次大小 (Batch Size)",
      vr_window_label: "VR 視窗大小",
      vr_aggression_label: "VR 分離強度 (Aggression)",
      demucs_stems_label: "Demucs 音軌",
      demucs_segment_label: "Demucs 區段 (Default 或數字)",
      demucs_overlap_label: "Demucs 重疊率 (0.0 - 0.99)",
      demucs_shifts_label: "Demucs 位移次數 (Shifts)",
      legend_run: "4. 執行與即時進度",
      btn_start_separate: "開始分離",
      btn_stop_job: "停止處理",
      job_idle: "目前待命中。",
      job_running: "處理中：{pct}%",
      job_done: "處理完成！已儲存 {count} 個檔案（耗時 {elapsed} 秒）。可前往「成品播放與混音」試聽。",
      job_cancelled: "已停止處理。",
      job_error: "處理失敗：{error}",
      console_summary: "處理日誌（詳細訊息）",
      heading_results: "成品播放與同步混音",
      results_hint: "完成音軌分離或音訊工具處理後，成品會自動顯示在這裡。你可以使用同步多音軌混音器（獨奏、靜音、音量、快轉／倒退 5 秒），或使用每一軌的原生播放器單獨試聽。",
      btn_open_export_folder: "開啟輸出資料夾",
      results_empty: "本次啟動尚未產生分離成品。完成一次音軌分離後，結果會自動出現在此處。",
      mixer_heading: "同步多音軌混音器",
      mixer_play: "同步播放全部音軌",
      mixer_pause: "暫停同步播放",
      mixer_loading: "正在載入並解碼音軌…",
      mixer_back5: "倒退 5 秒",
      mixer_fwd5: "前進 5 秒",
      mixer_restart: "回到開頭",
      mixer_time: "播放位置：{cur} / {dur}",
      stem_solo: "獨奏 {stem}",
      stem_mute: "靜音 {stem}",
      stem_volume: "{stem} 音量",
      stem_download: "下載音檔",
      heading_download: "模型下載中心",
      download_hint: "支援斷點續傳與完整性校驗。模型會儲存在本機模型資料夾中，下載完成後即可回到「音軌分離」選用。",
      legend_dl_filter: "搜尋與篩選模型",
      dl_search_label: "關鍵字搜尋",
      dl_arch_label: "架構分類",
      dl_status_label: "安裝狀態",
      filter_all: "全部",
      filter_not_installed: "尚未安裝",
      filter_installed: "已安裝",
      btn_refresh_catalog: "線上更新模型目錄",
      btn_open_models_folder: "開啟模型資料夾",
      dl_active_heading: "目前下載進度",
      btn_stop_download: "停止下載",
      dl_batch_group_label: "批次下載操作",
      btn_dl_select_all: "全選目前篩選結果",
      btn_dl_clear_selection: "取消全選",
      btn_dl_start_selected: "下載已選取的模型（{count} 個）",
      col_select: "選取",
      select_model_aria: "選取 {name}",
      dl_table_caption: "可下載的分離模型清單",
      col_model_name: "模型名稱",
      col_arch: "架構",
      col_type: "類型",
      col_status: "狀態",
      col_action: "操作",
      status_installed: "已安裝",
      status_not_installed: "未安裝",
      btn_download_model: "下載 {name}",
      btn_redownload_model: "檢查／補齊 {name}",
      btn_show_more: "顯示更多模型（尚有 {remain} 個）",
      dl_count: "共找到 {total} 個模型，目前顯示前 {shown} 個，已選取 {selected} 個（來源：{source}）。",
      dl_started: "開始下載模型：{name}",
      dl_started_batch: "開始下載（第 {idx}／{total} 個）：{name}",
      dl_progress: "下載中：{name}（{pct}%，{speed}）",
      dl_progress_batch: "下載中（第 {idx}／{total} 個）：{name}（{pct}%，{speed}）",
      dl_item_done: "已完成（第 {idx}／{total} 個）：{name}",
      dl_done: "模型下載完成：{name}，現在可於「音軌分離」選用。",
      dl_done_batch: "批次下載完成：共成功 {ok} 個，失敗 {fail} 個。現在可於「音軌分離」選用。",
      dl_selected_all: "已全選目前篩選出的 {count} 個模型。",
      dl_cleared_selection: "已取消全部選取。",
      dl_cancelled: "已停止下載模型。",
      dl_error: "下載失敗：{error}",
      heading_tools: "音訊工具",
      tools_hint: "提供變速、變調、音軌反相相減、時間對齊、參考母帶 (Matchering)、手動集成與進階修復模型。",
      legend_tool_select: "選擇工具與輸入檔案",
      tool_select_label: "音訊工具",
      tool_queue_summary: "此工具會處理「輸入音訊清單」中的檔案（目前共 {count} 個檔案）。",
      btn_manage_inputs: "前往管理輸入清單",
      tool_file_a_label: "音軌 A（主音訊／目標檔案）",
      tool_file_b_label: "音軌 B（次音訊／參考檔案）",
      btn_pick_file: "從 Finder 選擇",
      btn_upload_one: "上傳檔案",
      tool_stretch_label: "速度倍率（例如 1.0 為原速，0.5 放慢一倍，2.0 加快一倍）",
      tool_pitch_label: "升降半音數（-12 至 +12）",
      tool_manual_algo_label: "手動集成演算法",
      tool_model_label: "選擇對應模型",
      btn_run_tool: "執行音訊工具",
      heading_settings: "設定與 VoiceOver 操作說明",
      legend_a11y_settings: "無障礙偏好設定",
      opt_sr_announce: "語音播報處理與下載進度（開始、25%、50%、75%、完成與錯誤）",
      opt_high_contrast: "啟用高對比主題與粗焦點框",
      opt_reduce_motion: "減少動畫效果",
      legend_paths: "資料夾位置與維護",
      path_models: "模型資料夾",
      path_user_data: "設定與日誌資料夾",
      path_export: "目前輸出資料夾",
      btn_open_data_folder: "開啟設定資料夾",
      btn_reset_settings: "重設為預設值",
      reset_confirm_prompt: "確定要將所有模型與介面參數重設為預設值嗎？（已下載的模型與輸出資料夾不會被刪除）",
      reset_confirm_yes: "確認重設",
      guide_heading: "macOS VoiceOver 與鍵盤快捷操作指南",
      footer_text: "UVR for Blind — 本機執行（僅限 127.0.0.1），不會上傳任何音訊至網際網路。",
      msg_inputs_added: "已更新輸入清單，目前共 {count} 個音訊檔案。",
      msg_inputs_cleared: "已清空輸入音訊清單。",
      msg_export_updated: "輸出資料夾已更新為：{path}",
      msg_settings_saved: "設定已儲存。",
      msg_settings_reset: "所有設定已重設為預設值。",
      msg_models_refreshed: "已重新掃描本機模型清單。",
      msg_catalog_refreshed: "模型目錄已更新。",
      msg_uploading: "正在載入檔案：{name}…",
      msg_picker_cancelled: "已取消選擇。",
      msg_milestone: "進度已達 {pct}%。",
      msg_seeked: "目前播放位置：{cur}",
      guide_items: [
        "macOS 狀態列控制（VO+M 連按兩下）：在時間與電池電量旁可找到「UVR for Blind」，打開即可重新開啟網頁介面、開啟資料夾或結束程式。",
        "標準鍵盤導覽：按 Tab 與 Shift+Tab 可依序操作頁面上所有按鈕、下拉選單、核取方塊與音量滑桿。",
        "VoiceOver 標題跳轉：按 VO+Command+H 快速切換各主要區塊標題；按 VO+U 開啟轉輪，可依「標題」、「地標」、「表單控制項」快速移動。",
        "批次下載模型：在「下載中心」可勾選多個模型，或按「全選目前篩選結果」後一次排隊下載全部選取的模型。",
        "快速選檔：在 macOS 上點選「從 Finder 選擇音訊檔案」會直接開啟原生 Finder 視窗，完全支援 VoiceOver 且不需額外複製大型音檔。",
        "成品同步混音：分離完成後切到「成品播放與混音」，可用按鈕播放／暫停，並用獨奏、靜音、音量滑桿及前進／倒退 5 秒檢查每一條音軌。"
      ]
    },
    "en": {
      page_title: "UVR for Blind — Accessible Vocal & Stem Separator",
      skip_to_main: "Skip to main content",
      device_detecting: "Compute device: Detecting...",
      device_label: "Compute device: {label}",
      language_label: "Language",
      high_contrast_toggle: "High Contrast",
      quit_app: "Quit App",
      quit_confirm_prompt: "Shut down the UVR for Blind local server?",
      quit_confirm_yes: "Confirm Quit",
      cancel: "Cancel",
      nav_label: "Main sections",
      nav_separate: "Separation",
      nav_results: "Results & Mixer",
      nav_download: "Download Center",
      nav_tools: "Audio Tools",
      nav_settings: "Settings & Help",
      heading_separate: "Audio Separation & Ensemble",
      legend_inputs: "1. Select Input Audio Files",
      inputs_hint: "Supports WAV, FLAC, MP3, OGG, AIFF and more. On macOS, use 'Choose Audio Files in Finder' to avoid copying large files.",
      btn_pick_files: "Choose Audio Files in Finder",
      btn_upload_files: "Browse & Upload Files (Fallback)",
      btn_clear_inputs: "Clear List",
      manual_input_label: "Or paste a file or folder path",
      btn_add_path: "Add Path",
      input_list_heading: "Selected Audio Files ({count})",
      input_list_empty: "No audio files added yet.",
      btn_remove_item: "Remove {name}",
      legend_output: "2. Output Folder & Format",
      export_path_label: "Output folder path",
      btn_apply: "Apply",
      btn_pick_folder: "Choose Folder in Finder",
      btn_open_folder: "Open Folder",
      opt_save_to_input: "Save output files directly next to each input file",
      save_format_label: "Output format",
      wav_type_label: "WAV bit depth",
      mp3_bitrate_label: "MP3 bitrate",
      format_hint: "WAV and FLAC export directly without ffmpeg; only MP3 export requires ffmpeg.",
      legend_method: "3. Separation Method & Model",
      method_label: "Process method",
      model_label: "Model",
      btn_refresh: "Refresh",
      choose_model: "Choose Model",
      no_models_hint: "No models are installed for this method yet. Open the Download Center to install one.",
      btn_go_download: "Open Download Center",
      ensemble_stem_label: "Ensemble main stem pair",
      ensemble_algo_label: "Ensemble algorithm",
      ensemble_models_legend: "Select models to ensemble (at least 2)",
      ensemble_empty: "No models installed for ensemble mode yet. Download at least 2 models from the Download Center.",
      opt_gpu: "Use GPU / Apple Silicon (MPS) acceleration",
      opt_primary_only: "Primary stem only",
      opt_secondary_only: "Secondary stem only",
      opt_normalize: "Normalize output volume",
      advanced_summary: "Advanced Model Parameters (Optional)",
      opt_sample_mode: "Enable sample clip mode",
      sample_seconds_label: "Sample duration (seconds)",
      opt_tta: "Enable TTA (higher quality, slower)",
      mdx_segment_label: "MDX segment size",
      mdx_overlap_label: "MDX overlap",
      batch_size_label: "Batch size",
      vr_window_label: "VR window size",
      vr_aggression_label: "VR aggression",
      demucs_stems_label: "Demucs stems",
      demucs_segment_label: "Demucs segment (Default or number)",
      demucs_overlap_label: "Demucs overlap (0.0 - 0.99)",
      demucs_shifts_label: "Demucs shifts",
      legend_run: "4. Run & Live Progress",
      btn_start_separate: "Start Separation",
      btn_stop_job: "Stop Processing",
      job_idle: "Idle.",
      job_running: "Processing: {pct}%",
      job_done: "Finished! Saved {count} file(s) in {elapsed}s. Open Results & Mixer to listen.",
      job_cancelled: "Processing stopped.",
      job_error: "Processing failed: {error}",
      console_summary: "Process Log (Console)",
      heading_results: "Finished Results & Synchronized Mixer",
      results_hint: "Separated stems and processed files appear here automatically. Use the synchronized multi-stem mixer (Solo, Mute, Volume, -5s/+5s) or the native audio player for each stem.",
      btn_open_export_folder: "Open Output Folder",
      results_empty: "No outputs yet in this session. Complete a separation or audio tool run to listen here.",
      mixer_heading: "Synchronized Multi-Stem Mixer",
      mixer_play: "Play All Stems Synchronized",
      mixer_pause: "Pause Synchronized Playback",
      mixer_loading: "Loading and decoding stems...",
      mixer_back5: "Back 5s",
      mixer_fwd5: "Forward 5s",
      mixer_restart: "Restart",
      mixer_time: "Position: {cur} / {dur}",
      stem_solo: "Solo {stem}",
      stem_mute: "Mute {stem}",
      stem_volume: "{stem} volume",
      stem_download: "Download file",
      heading_download: "Model Download Center",
      download_hint: "Resumable, verified downloads saved directly to your local models folder.",
      legend_dl_filter: "Search & Filter Models",
      dl_search_label: "Search",
      dl_arch_label: "Architecture",
      dl_status_label: "Install status",
      filter_all: "All",
      filter_not_installed: "Not installed",
      filter_installed: "Installed",
      btn_refresh_catalog: "Refresh Online Catalog",
      btn_open_models_folder: "Open Models Folder",
      dl_active_heading: "Active Download",
      btn_stop_download: "Stop Download",
      dl_batch_group_label: "Batch download actions",
      btn_dl_select_all: "Select All Filtered",
      btn_dl_clear_selection: "Clear Selection",
      btn_dl_start_selected: "Download Selected ({count})",
      col_select: "Select",
      select_model_aria: "Select {name}",
      dl_table_caption: "Downloadable separation models",
      col_model_name: "Model Name",
      col_arch: "Architecture",
      col_type: "Type",
      col_status: "Status",
      col_action: "Action",
      status_installed: "Installed",
      status_not_installed: "Not installed",
      btn_download_model: "Download {name}",
      btn_redownload_model: "Verify / Download {name}",
      btn_show_more: "Show more models ({remain} remaining)",
      dl_count: "Found {total} models, showing first {shown}, {selected} selected (source: {source}).",
      dl_started: "Downloading model: {name}",
      dl_started_batch: "Downloading ({idx}/{total}): {name}",
      dl_progress: "Downloading {name}: {pct}% ({speed})",
      dl_progress_batch: "Downloading ({idx}/{total}) {name}: {pct}% ({speed})",
      dl_item_done: "Finished ({idx}/{total}): {name}",
      dl_done: "Download complete: {name}. Ready to use in Separation.",
      dl_done_batch: "Batch download complete: {ok} succeeded, {fail} failed. Ready to use in Separation.",
      dl_selected_all: "Selected all {count} filtered models.",
      dl_cleared_selection: "Selection cleared.",
      dl_cancelled: "Download stopped.",
      dl_error: "Download failed: {error}",
      heading_tools: "Audio Tools",
      tools_hint: "Time stretch, pitch shift, phase invert, align tracks, Matchering reference mastering, manual ensemble, and restoration models.",
      legend_tool_select: "Tool & Inputs",
      tool_select_label: "Audio tool",
      tool_queue_summary: "Uses the files in your Input Audio list ({count} file(s) currently selected).",
      btn_manage_inputs: "Manage Input List",
      tool_file_a_label: "Track A (Primary / Target file)",
      tool_file_b_label: "Track B (Secondary / Reference file)",
      btn_pick_file: "Choose in Finder",
      btn_upload_one: "Upload File",
      tool_stretch_label: "Time stretch rate (1.0 = original, 0.5 = half speed, 2.0 = double speed)",
      tool_pitch_label: "Pitch shift semitones (-12 to +12)",
      tool_manual_algo_label: "Manual ensemble algorithm",
      tool_model_label: "Select model",
      btn_run_tool: "Run Audio Tool",
      heading_settings: "Settings & VoiceOver Guide",
      legend_a11y_settings: "Accessibility Preferences",
      opt_sr_announce: "Announce processing and download milestones (start, 25%, 50%, 75%, done, errors)",
      opt_high_contrast: "Enable high-contrast theme and bold focus outlines",
      opt_reduce_motion: "Reduce motion",
      legend_paths: "Folders & Maintenance",
      path_models: "Models folder",
      path_user_data: "Settings & logs folder",
      path_export: "Current output folder",
      btn_open_data_folder: "Open Settings Folder",
      btn_reset_settings: "Reset to Defaults",
      reset_confirm_prompt: "Reset all model and UI settings to defaults? Downloaded models and output files are kept.",
      reset_confirm_yes: "Confirm Reset",
      guide_heading: "macOS VoiceOver & Keyboard Navigation Guide",
      footer_text: "UVR for Blind — Runs locally on 127.0.0.1 only. Your audio never leaves your computer.",
      msg_inputs_added: "Input list updated: {count} audio file(s).",
      msg_inputs_cleared: "Input audio list cleared.",
      msg_export_updated: "Output folder updated to: {path}",
      msg_settings_saved: "Settings saved.",
      msg_settings_reset: "Settings reset to defaults.",
      msg_models_refreshed: "Installed models refreshed.",
      msg_catalog_refreshed: "Model catalog refreshed.",
      msg_uploading: "Loading file: {name}...",
      msg_picker_cancelled: "Selection cancelled.",
      msg_milestone: "Progress reached {pct}%.",
      msg_seeked: "Playback position: {cur}",
      guide_items: [
        "macOS Status Bar (press VO+M twice): find 'UVR for Blind' next to the Clock and Battery to reopen this Web UI, open folders, or quit the app cleanly.",
        "Keyboard navigation: press Tab and Shift+Tab to move through every button, dropdown, checkbox, and volume slider.",
        "VoiceOver headings & rotor: press VO+Command+H to jump between sections, or VO+U to open the Rotor for Headings, Landmarks, and Form Controls.",
        "Batch model downloads: in Download Center, check multiple models or press 'Select All Filtered', then download them in one queue.",
        "Fast macOS file selection: 'Choose Audio Files in Finder' opens the native macOS Finder dialog directly with full VoiceOver support.",
        "Synchronized stem mixer: switch to Results & Mixer after separation to play/pause all stems together, toggle Solo/Mute, adjust 0-200% volume, and seek -5s/+5s."
      ]
    }
  };

  const TOOL_MODEL_CONFIG = {
    "Apollo": { arch: "Apollo", settingKey: "apollo_model" },
    "MedleyVox": { arch: "MedleyVox", settingKey: "medleyvox_model" },
    "UniverSR": { arch: "UniverSR", settingKey: "universr_model" },
    "Historical Denoiser": { arch: "Historical Denoiser", settingKey: "historical_denoiser_model" },
    "AudioSR": { arch: "AudioSR", settingKey: "audiosr_model" },
    "MIDI Transcription": { arch: "MIDI Transcription", settingKey: "midi_model" }
  };

  const state = {
    lang: localStorage.getItem("uvr_lang") || "zh-Hant",
    snapshot: null,
    catalog: null,
    catalogLimit: 120,
    activePanel: "panel-separate",
    eventSource: null,
    activeMixers: new Map(),
    ensembleSelected: new Set(),
    selectedDownloadKeys: new Set()
  };

  if (!I18N[state.lang]) state.lang = "zh-Hant";

  function t(key, vars = {}) {
    const dict = I18N[state.lang] || I18N["zh-Hant"];
    let str = dict[key] ?? I18N["en"][key] ?? key;
    for (const [k, v] of Object.entries(vars)) {
      str = str.replaceAll(`{${k}}`, String(v));
    }
    return str;
  }

  function $(id) {
    return document.getElementById(id);
  }

  // Screen-reader live region announcer (clears first so Safari VoiceOver repeats reliably)
  let announceTimer = null;
  function announce(message, priority = "polite") {
    if (!message) return;
    const node = $(priority === "assertive" ? "live-assertive" : "live-polite");
    if (!node) return;
    node.textContent = "";
    clearTimeout(announceTimer);
    announceTimer = setTimeout(() => {
      node.textContent = message;
    }, 45);
  }

  function showBanner(message, kind = "info") {
    const el = $("status-banner");
    if (!el) return;
    el.textContent = message;
    el.className = "status-banner" + (kind === "error" ? " is-error" : kind === "success" ? " is-success" : "");
    el.hidden = !message;
    announce(message, kind === "error" ? "assertive" : "polite");
  }

  function formatTime(sec) {
    const s = Math.max(0, Math.floor(Number(sec) || 0));
    const m = Math.floor(s / 60);
    const rem = s % 60;
    return `${m}:${String(rem).padStart(2, "0")}`;
  }

  function formatSpeed(bps) {
    const v = Number(bps) || 0;
    if (v >= 1024 * 1024) return `${(v / (1024 * 1024)).toFixed(1)} MB/s`;
    if (v >= 1024) return `${(v / 1024).toFixed(0)} KB/s`;
    return `${Math.round(v)} B/s`;
  }

  function basename(p) {
    if (!p) return "";
    const parts = String(p).split(/[\\/]/);
    return parts[parts.length - 1] || p;
  }

  async function apiGet(url) {
    const resp = await fetch(url, { credentials: "same-origin" });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(data.error || `HTTP ${resp.status}`);
    return data;
  }

  async function apiPost(url, body = {}) {
    const resp = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(data.error || `HTTP ${resp.status}`);
    return data;
  }

  async function uploadFile(file, addToInputs = true) {
    showBanner(t("msg_uploading", { name: file.name }));
    const url = `/api/upload?add=${addToInputs ? "1" : "0"}&filename=${encodeURIComponent(file.name)}`;
    const resp = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "X-Filename": encodeURIComponent(file.name) },
      body: file
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) throw new Error(data.error || `HTTP ${resp.status}`);
    return data;
  }

  function populateSelect(selectEl, options, selectedValue) {
    selectEl.innerHTML = "";
    for (const opt of options) {
      const o = document.createElement("option");
      if (typeof opt === "string") {
        o.value = opt;
        o.textContent = opt;
      } else {
        o.value = opt.value;
        o.textContent = opt.label;
      }
      selectEl.appendChild(o);
    }
    if (selectedValue !== undefined && selectedValue !== null) {
      selectEl.value = String(selectedValue);
    }
  }

  // ---- Localization ----
  function applyI18n() {
    document.documentElement.lang = state.lang;
    document.title = t("page_title");
    $("lang-select").value = state.lang;

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key === "input_list_heading" || key === "btn_dl_start_selected") return;
      el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
      el.setAttribute("aria-label", t(el.getAttribute("data-i18n-aria")));
    });

    const guideList = $("guide-list");
    guideList.innerHTML = "";
    const items = I18N[state.lang].guide_items || [];
    for (const text of items) {
      const li = document.createElement("li");
      li.textContent = text;
      guideList.appendChild(li);
    }

    if (state.snapshot) {
      renderDevice(state.snapshot.device);
      renderInputs(state.snapshot.inputs);
      renderMethodControls();
      renderJobStatus(state.snapshot.job);
      renderResults(state.snapshot.results);
      renderToolControls();
    }
    if (state.catalog) {
      renderCatalogTable();
    } else {
      updateDownloadSelectionUI();
    }
  }

  function applyContrastAndMotion(settings) {
    const high = Boolean(settings.is_high_contrast_outlines);
    const reduce = Boolean(settings.is_reduce_motion);
    document.documentElement.dataset.contrast = high ? "high" : "normal";
    document.documentElement.dataset.reduceMotion = reduce ? "true" : "false";
    $("btn-contrast").setAttribute("aria-pressed", high ? "true" : "false");
    $("opt-high-contrast").checked = high;
    $("opt-reduce-motion").checked = reduce;
    $("opt-sr-announce").checked = Boolean(settings.is_screen_reader_announcements);
  }

  // ---- Panel switching ----
  function switchPanel(panelId, moveFocus = true) {
    state.activePanel = panelId;
    document.querySelectorAll(".panel").forEach((sec) => {
      sec.hidden = sec.id !== panelId;
    });
    document.querySelectorAll(".nav-btn").forEach((btn) => {
      if (btn.dataset.panel === panelId) {
        btn.setAttribute("aria-current", "page");
      } else {
        btn.removeAttribute("aria-current");
      }
    });
    if (panelId === "panel-download" && !state.catalog) {
      loadCatalog(false);
    }
    if (moveFocus) {
      const heading = document.querySelector(`#${panelId} h2`);
      if (heading) heading.focus();
    }
  }

  // ---- Renderers ----
  function renderDevice(device) {
    if (!device || !device.ready) {
      $("device-badge").textContent = t("device_detecting");
      return;
    }
    $("device-badge").textContent = t("device_label", { label: device.label || "CPU" });
  }

  function renderInputs(inputs) {
    const list = inputs || [];
    $("input-list-heading").textContent = t("input_list_heading", { count: list.length });
    $("tool-queue-summary").textContent = t("tool_queue_summary", { count: list.length });
    const ul = $("input-list");
    ul.innerHTML = "";
    if (!list.length) {
      const li = document.createElement("li");
      li.textContent = t("input_list_empty");
      ul.appendChild(li);
      return;
    }
    for (const filePath of list) {
      const li = document.createElement("li");
      const meta = document.createElement("div");
      meta.className = "item-meta";
      const nameSpan = document.createElement("strong");
      const name = basename(filePath);
      nameSpan.textContent = name;
      const pathSpan = document.createElement("span");
      pathSpan.className = "item-path";
      pathSpan.textContent = filePath;
      meta.append(nameSpan, pathSpan);

      const rmBtn = document.createElement("button");
      rmBtn.type = "button";
      rmBtn.className = "btn btn-secondary";
      rmBtn.textContent = t("btn_remove_item", { name });
      rmBtn.addEventListener("click", async () => {
        try {
          const res = await apiPost("/api/inputs", { action: "remove", path: filePath });
          state.snapshot.inputs = res.inputs;
          renderInputs(res.inputs);
          announce(t("msg_inputs_added", { count: res.inputs.length }));
        } catch (err) {
          showBanner(err.message, "error");
        }
      });

      li.append(meta, rmBtn);
      ul.appendChild(li);
    }
  }

  function renderFormatVisibility() {
    const fmt = $("save-format").value;
    $("wrap-wav-type").hidden = fmt !== "WAV";
    $("wrap-mp3-bitrate").hidden = fmt !== "MP3";
  }

  function renderMethodControls() {
    if (!state.snapshot) return;
    const method = $("process-method").value || state.snapshot.settings.chosen_process_method;
    const isEnsemble = method === "Ensemble Mode";
    $("wrap-single-model").hidden = isEnsemble;
    $("ensemble-section").hidden = !isEnsemble;

    const byArch = state.snapshot.models.by_arch || {};
    if (!isEnsemble) {
      const archKey = method === "VR Architecture" ? "VR Arch" : method;
      const settingKey =
        method === "VR Architecture" ? "vr_model" :
        method === "Demucs" ? "demucs_model" : "mdx_net_model";
      const installed = byArch[archKey] || [];
      const opts = [{ value: "Choose Model", label: t("choose_model") }].concat(
        installed.map((m) => ({ value: m, label: m }))
      );
      const current = state.snapshot.settings[settingKey] || "Choose Model";
      populateSelect($("single-model"), opts, installed.includes(current) ? current : "Choose Model");
      $("model-empty-hint").hidden = installed.length > 0;
    } else {
      $("model-empty-hint").hidden = true;
      renderEnsembleModels();
    }
  }

  function renderEnsembleModels() {
    const container = $("ensemble-models-list");
    container.innerHTML = "";
    const tags = (state.snapshot && state.snapshot.models && state.snapshot.models.ensemble_tags) || [];
    if (!tags.length) {
      const p = document.createElement("p");
      p.className = "hint";
      p.textContent = t("ensemble_empty");
      container.appendChild(p);
      return;
    }
    tags.forEach((tag, idx) => {
      const row = document.createElement("div");
      row.className = "checkbox-row";
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.id = `ens-model-${idx}`;
      cb.value = tag;
      cb.checked = state.ensembleSelected.has(tag);
      cb.addEventListener("change", () => {
        if (cb.checked) state.ensembleSelected.add(tag);
        else state.ensembleSelected.delete(tag);
      });
      const lbl = document.createElement("label");
      lbl.htmlFor = cb.id;
      lbl.textContent = tag;
      row.append(cb, lbl);
      container.appendChild(row);
    });
  }

  function renderJobStatus(job) {
    if (!job) return;
    const running = Boolean(job.running);
    const pct = Number(job.progress) || 0;
    $("btn-start-separate").disabled = running;
    $("btn-run-tool").disabled = running;
    $("btn-stop-job").disabled = !running;
    $("btn-stop-tool").disabled = !running;

    $("job-progress").value = pct;
    $("tool-progress").value = pct;

    let text = t("job_idle");
    if (running) {
      text = t("job_running", { pct: pct.toFixed(1) });
    } else if (job.error) {
      text = t("job_error", { error: job.error });
    } else if (job.message) {
      text = job.message;
    }
    $("job-status-text").textContent = text;
    $("tool-status-text").textContent = text;
  }

  // ---- Web Audio Synchronized Multi-Stem Mixer ----
  class StemMixer {
    constructor(track, controls) {
      this.track = track;
      this.controls = controls; // { btnPlay, btnBack, btnFwd, btnRestart, timeEl, stemStates }
      this.ctx = null;
      this.buffers = [];
      this.gains = [];
      this.sources = [];
      this.loaded = false;
      this.loading = false;
      this.playing = false;
      this.offset = 0;
      this.startedAt = 0;
      this.duration = 0;
      this.rafId = null;
    }

    async ensureLoaded() {
      if (this.loaded) return true;
      if (this.loading) return false;
      this.loading = true;
      this.controls.btnPlay.disabled = true;
      this.controls.timeEl.textContent = t("mixer_loading");
      announce(t("mixer_loading"));
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) throw new Error("Web Audio API not supported in this browser.");
        this.ctx = new AudioCtx();
        const decoded = [];
        for (const stem of this.track.stems) {
          const url = `/api/audio?path=${encodeURIComponent(stem.path)}`;
          const resp = await fetch(url, { credentials: "same-origin" });
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          const arr = await resp.arrayBuffer();
          const buf = await this.ctx.decodeAudioData(arr);
          decoded.push(buf);
        }
        this.buffers = decoded;
        this.duration = Math.max(...decoded.map((b) => b.duration), 0);
        this.loaded = true;
        this.updateTimeDisplay();
        return true;
      } catch (err) {
        showBanner(err.message, "error");
        return false;
      } finally {
        this.loading = false;
        this.controls.btnPlay.disabled = false;
      }
    }

    computeGain(idx) {
      const states = this.controls.stemStates;
      const anySolo = states.some((s) => s.solo);
      const st = states[idx];
      if (anySolo && !st.solo) return 0;
      if (st.mute) return 0;
      return st.volume;
    }

    applyGains() {
      if (!this.ctx) return;
      this.gains.forEach((g, idx) => {
        g.gain.setTargetAtTime(this.computeGain(idx), this.ctx.currentTime, 0.015);
      });
    }

    currentPosition() {
      if (!this.playing || !this.ctx) return this.offset;
      return Math.min(this.duration, this.offset + (this.ctx.currentTime - this.startedAt));
    }

    updateTimeDisplay() {
      this.controls.timeEl.textContent = t("mixer_time", {
        cur: formatTime(this.currentPosition()),
        dur: formatTime(this.duration)
      });
    }

    _stopSources() {
      for (const src of this.sources) {
        try { src.stop(); } catch (_) {}
      }
      this.sources = [];
      this.gains = [];
      if (this.rafId) {
        cancelAnimationFrame(this.rafId);
        this.rafId = null;
      }
    }

    async togglePlay() {
      if (this.playing) {
        this.pause();
        return;
      }
      const ok = await this.ensureLoaded();
      if (!ok) return;
      await this.playFrom(this.offset >= this.duration - 0.05 ? 0 : this.offset);
    }

    async playFrom(pos) {
      if (!this.loaded) {
        const ok = await this.ensureLoaded();
        if (!ok) return;
      }
      if (this.ctx.state === "suspended") await this.ctx.resume();
      this._stopSources();
      this.offset = Math.max(0, Math.min(this.duration, pos));
      this.startedAt = this.ctx.currentTime;
      this.playing = true;
      this.controls.btnPlay.textContent = t("mixer_pause");

      this.buffers.forEach((buf, idx) => {
        const src = this.ctx.createBufferSource();
        src.buffer = buf;
        const gain = this.ctx.createGain();
        gain.gain.value = this.computeGain(idx);
        src.connect(gain).connect(this.ctx.destination);
        if (this.offset < buf.duration) {
          src.start(0, this.offset);
        }
        this.sources.push(src);
        this.gains.push(gain);
      });

      const tick = () => {
        if (!this.playing) return;
        const cur = this.currentPosition();
        this.updateTimeDisplay();
        if (cur >= this.duration - 0.02) {
          this.pause(true);
          return;
        }
        this.rafId = requestAnimationFrame(tick);
      };
      this.rafId = requestAnimationFrame(tick);
    }

    pause(ended = false) {
      if (this.playing) {
        this.offset = ended ? 0 : this.currentPosition();
        this.playing = false;
        this._stopSources();
      }
      this.controls.btnPlay.textContent = t("mixer_play");
      this.updateTimeDisplay();
    }

    async seekBy(delta) {
      const ok = await this.ensureLoaded();
      if (!ok) return;
      const target = Math.max(0, Math.min(this.duration, this.currentPosition() + delta));
      if (this.playing) {
        await this.playFrom(target);
      } else {
        this.offset = target;
        this.updateTimeDisplay();
      }
      announce(t("msg_seeked", { cur: formatTime(target) }));
    }

    destroy() {
      this.pause();
      if (this.ctx) {
        this.ctx.close().catch(() => {});
        this.ctx = null;
      }
    }
  }

  function renderResults(results) {
    for (const m of state.activeMixers.values()) m.destroy();
    state.activeMixers.clear();

    const container = $("results-container");
    container.innerHTML = "";
    const list = results || [];
    if (!list.length) {
      const p = document.createElement("p");
      p.className = "card";
      p.textContent = t("results_empty");
      container.appendChild(p);
      return;
    }

    list.forEach((bundle, bIdx) => {
      (bundle.tracks || []).forEach((track, tIdx) => {
        const card = document.createElement("article");
        card.className = "result-card";

        const h3 = document.createElement("h3");
        h3.textContent = `${track.source_name} — ${bundle.label} (${bundle.created_at})`;
        card.appendChild(h3);

        const stemStates = track.stems.map(() => ({ solo: false, mute: false, volume: 1.0 }));
        const mixerControls = { stemStates };

        // Synchronized mixer bar if >= 1 stem
        const mixerBar = document.createElement("div");
        mixerBar.className = "mixer-bar";
        const mixerTitle = document.createElement("strong");
        mixerTitle.textContent = t("mixer_heading");
        const btnRow = document.createElement("div");
        btnRow.className = "button-row";

        const btnPlay = document.createElement("button");
        btnPlay.type = "button";
        btnPlay.className = "btn btn-primary";
        btnPlay.textContent = t("mixer_play");

        const btnBack = document.createElement("button");
        btnBack.type = "button";
        btnBack.className = "btn btn-secondary";
        btnBack.textContent = t("mixer_back5");

        const btnFwd = document.createElement("button");
        btnFwd.type = "button";
        btnFwd.className = "btn btn-secondary";
        btnFwd.textContent = t("mixer_fwd5");

        const btnRestart = document.createElement("button");
        btnRestart.type = "button";
        btnRestart.className = "btn btn-secondary";
        btnRestart.textContent = t("mixer_restart");

        const timeEl = document.createElement("span");
        timeEl.textContent = t("mixer_time", { cur: "0:00", dur: "0:00" });

        mixerControls.btnPlay = btnPlay;
        mixerControls.btnBack = btnBack;
        mixerControls.btnFwd = btnFwd;
        mixerControls.btnRestart = btnRestart;
        mixerControls.timeEl = timeEl;

        const mixer = new StemMixer(track, mixerControls);
        state.activeMixers.set(`${bIdx}-${tIdx}`, mixer);

        btnPlay.addEventListener("click", () => mixer.togglePlay());
        btnBack.addEventListener("click", () => mixer.seekBy(-5));
        btnFwd.addEventListener("click", () => mixer.seekBy(5));
        btnRestart.addEventListener("click", () => mixer.seekBy(-999999));

        btnRow.append(btnPlay, btnBack, btnFwd, btnRestart, timeEl);
        mixerBar.append(mixerTitle, btnRow);
        card.appendChild(mixerBar);

        track.stems.forEach((stem, sIdx) => {
          const stemBox = document.createElement("div");
          stemBox.className = "stem-row";

          const title = document.createElement("div");
          const strong = document.createElement("strong");
          strong.textContent = stem.stem;
          const fileMeta = document.createElement("span");
          fileMeta.className = "item-path";
          fileMeta.textContent = ` — ${stem.filename}`;
          title.append(strong, fileMeta);
          stemBox.appendChild(title);

          const ctrlRow = document.createElement("div");
          ctrlRow.className = "stem-controls";

          const soloId = `solo-${bIdx}-${tIdx}-${sIdx}`;
          const soloWrap = document.createElement("div");
          soloWrap.className = "checkbox-row";
          const soloCb = document.createElement("input");
          soloCb.type = "checkbox";
          soloCb.id = soloId;
          soloCb.addEventListener("change", () => {
            stemStates[sIdx].solo = soloCb.checked;
            mixer.applyGains();
          });
          const soloLbl = document.createElement("label");
          soloLbl.htmlFor = soloId;
          soloLbl.textContent = t("stem_solo", { stem: stem.stem });
          soloWrap.append(soloCb, soloLbl);

          const muteId = `mute-${bIdx}-${tIdx}-${sIdx}`;
          const muteWrap = document.createElement("div");
          muteWrap.className = "checkbox-row";
          const muteCb = document.createElement("input");
          muteCb.type = "checkbox";
          muteCb.id = muteId;
          muteCb.addEventListener("change", () => {
            stemStates[sIdx].mute = muteCb.checked;
            mixer.applyGains();
          });
          const muteLbl = document.createElement("label");
          muteLbl.htmlFor = muteId;
          muteLbl.textContent = t("stem_mute", { stem: stem.stem });
          muteWrap.append(muteCb, muteLbl);

          const volId = `vol-${bIdx}-${tIdx}-${sIdx}`;
          const volWrap = document.createElement("div");
          volWrap.className = "stem-volume-wrap";
          const volLbl = document.createElement("label");
          volLbl.htmlFor = volId;
          volLbl.textContent = t("stem_volume", { stem: stem.stem });
          const volRange = document.createElement("input");
          volRange.type = "range";
          volRange.id = volId;
          volRange.min = "0";
          volRange.max = "200";
          volRange.step = "5";
          volRange.value = "100";
          volRange.setAttribute("aria-valuetext", "100%");
          const volVal = document.createElement("span");
          volVal.textContent = "100%";
          volRange.addEventListener("input", () => {
            const pct = Number(volRange.value);
            stemStates[sIdx].volume = pct / 100;
            volVal.textContent = `${pct}%`;
            volRange.setAttribute("aria-valuetext", `${pct}%`);
            mixer.applyGains();
          });
          volWrap.append(volLbl, volRange, volVal);

          const dlLink = document.createElement("a");
          dlLink.className = "btn btn-secondary";
          dlLink.href = `/api/audio?path=${encodeURIComponent(stem.path)}`;
          dlLink.download = stem.filename;
          dlLink.textContent = t("stem_download");

          ctrlRow.append(soloWrap, muteWrap, volWrap, dlLink);
          stemBox.appendChild(ctrlRow);

          const audio = document.createElement("audio");
          audio.controls = true;
          audio.preload = "none";
          audio.src = `/api/audio?path=${encodeURIComponent(stem.path)}`;
          audio.setAttribute("aria-label", `${track.source_name} ${stem.stem}`);
          stemBox.appendChild(audio);

          card.appendChild(stemBox);
        });

        container.appendChild(card);
      });
    });
  }

  // ---- Download Center ----
  async function loadCatalog(refresh = false) {
    try {
      const cat = await apiGet(`/api/catalog?refresh=${refresh ? "1" : "0"}`);
      state.catalog = cat;
      state.catalogLimit = 120;
      const archOpts = [{ value: "all", label: t("filter_all") }].concat(
        (cat.archs || []).map((a) => ({ value: a, label: a }))
      );
      const prevArch = $("dl-arch").value || "all";
      populateSelect($("dl-arch"), archOpts, prevArch);
      renderCatalogTable();
      if (refresh) showBanner(t("msg_catalog_refreshed"), "success");
    } catch (err) {
      showBanner(err.message, "error");
    }
  }

  function getFilteredCatalogEntries() {
    if (!state.catalog) return [];
    const q = ($("dl-search").value || "").trim().toLowerCase();
    const arch = $("dl-arch").value || "all";
    const statusFilter = $("dl-installed-filter").value || "all";
    return state.catalog.entries.filter((e) => {
      if (arch !== "all" && e.arch !== arch) return false;
      if (statusFilter === "installed" && !e.installed) return false;
      if (statusFilter === "not_installed" && e.installed) return false;
      if (q) {
        const hay = `${e.name} ${e.arch} ${e.family} ${e.model_type} ${e.network}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function updateDownloadSelectionUI() {
    const count = state.selectedDownloadKeys.size;
    const dlRunning = Boolean(state.snapshot && state.snapshot.download && state.snapshot.download.running);
    const btnStart = $("btn-dl-start-selected");
    const btnClear = $("btn-dl-clear-selection");
    const btnAll = $("btn-dl-select-all");
    if (btnStart) {
      btnStart.textContent = t("btn_dl_start_selected", { count });
      btnStart.disabled = dlRunning || count === 0;
    }
    if (btnClear) {
      btnClear.disabled = dlRunning || count === 0;
    }
    if (btnAll) {
      btnAll.disabled = dlRunning || !state.catalog;
    }
  }

  function renderCatalogTable() {
    if (!state.catalog) return;
    const filtered = getFilteredCatalogEntries();
    const shown = filtered.slice(0, state.catalogLimit);
    $("dl-count-text").textContent = t("dl_count", {
      total: filtered.length,
      shown: shown.length,
      selected: state.selectedDownloadKeys.size,
      source: state.catalog.source || "bundled"
    });
    updateDownloadSelectionUI();

    const tbody = $("dl-table-body");
    tbody.innerHTML = "";
    const dlRunning = Boolean(state.snapshot && state.snapshot.download && state.snapshot.download.running);

    shown.forEach((entry, idx) => {
      const tr = document.createElement("tr");

      const tdSel = document.createElement("td");
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.id = `dl-sel-${idx}`;
      cb.checked = state.selectedDownloadKeys.has(entry.key);
      cb.disabled = dlRunning;
      cb.setAttribute("aria-label", t("select_model_aria", { name: entry.name }));
      cb.addEventListener("change", () => {
        if (cb.checked) state.selectedDownloadKeys.add(entry.key);
        else state.selectedDownloadKeys.delete(entry.key);
        updateDownloadSelectionUI();
        $("dl-count-text").textContent = t("dl_count", {
          total: filtered.length,
          shown: shown.length,
          selected: state.selectedDownloadKeys.size,
          source: state.catalog.source || "bundled"
        });
      });
      tdSel.appendChild(cb);

      const tdName = document.createElement("td");
      tdName.textContent = entry.name;

      const tdArch = document.createElement("td");
      tdArch.textContent = entry.arch;

      const tdType = document.createElement("td");
      tdType.textContent = entry.model_type || entry.family || "—";

      const tdStatus = document.createElement("td");
      tdStatus.textContent = entry.installed ? t("status_installed") : t("status_not_installed");

      const tdAct = document.createElement("td");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = entry.installed ? "btn btn-secondary" : "btn btn-primary";
      btn.disabled = dlRunning;
      btn.textContent = entry.installed
        ? t("btn_redownload_model", { name: entry.name })
        : t("btn_download_model", { name: entry.name });
      btn.addEventListener("click", async () => {
        try {
          await apiPost("/api/download", { key: entry.key });
        } catch (err) {
          showBanner(err.message, "error");
        }
      });
      tdAct.appendChild(btn);

      tr.append(tdSel, tdName, tdArch, tdType, tdStatus, tdAct);
      tbody.appendChild(tr);
    });

    const remain = filtered.length - shown.length;
    const moreBtn = $("btn-dl-show-more");
    moreBtn.hidden = remain <= 0;
    if (remain > 0) {
      moreBtn.textContent = t("btn_show_more", { remain });
    }
  }

  function renderDownloadStatus(dl) {
    if (!dl) return;
    if (state.snapshot) state.snapshot.download = dl;
    const card = $("dl-progress-card");
    card.hidden = !dl.running;
    if (dl.running) {
      $("dl-progress").value = Number(dl.percent) || 0;
      const total = Number(dl.queue_total) || 1;
      const idx = Number(dl.queue_index) || 1;
      const key = total > 1 ? "dl_progress_batch" : "dl_progress";
      $("dl-status-text").textContent = t(key, {
        idx,
        total,
        name: dl.name || dl.file_name || "",
        pct: (Number(dl.percent) || 0).toFixed(1),
        speed: formatSpeed(dl.speed_bps)
      });
    }
    if (state.catalog) renderCatalogTable();
    else updateDownloadSelectionUI();
  }

  // ---- Audio Tools ----
  function renderToolControls() {
    if (!state.snapshot) return;
    const tool = $("tool-select").value;
    const dualTools = state.snapshot.choices.dual_tools || [];
    const isDual = dualTools.includes(tool);

    $("tool-single-info").hidden = isDual;
    $("tool-dual-inputs").hidden = !isDual;
    $("tool-param-stretch").hidden = tool !== "Time Stretch";
    $("tool-param-pitch").hidden = tool !== "Pitch Shift";
    $("tool-param-manual-ens").hidden = tool !== "Manual Ensemble";

    const modelCfg = TOOL_MODEL_CONFIG[tool];
    $("tool-param-model").hidden = !modelCfg;
    if (modelCfg) {
      const list = (state.snapshot.models.by_arch || {})[modelCfg.arch] || [];
      const opts = [{ value: "Choose Model", label: t("choose_model") }].concat(
        list.map((m) => ({ value: m, label: m }))
      );
      const cur = state.snapshot.settings[modelCfg.settingKey] || "Choose Model";
      populateSelect($("tool-model-select"), opts, list.includes(cur) ? cur : "Choose Model");
    }
  }

  // ---- Hydrate initial snapshot ----
  function hydrate(snap) {
    state.snapshot = snap;
    const s = snap.settings;
    const ch = snap.choices;

    // Hide native macOS Finder buttons on non-macOS systems
    const nativePicker = Boolean(snap.native_picker);
    ["btn-pick-files", "btn-pick-folder", "btn-tool-pick-files", "btn-pick-file-a", "btn-pick-file-b"].forEach((id) => {
      const el = $(id);
      if (el) el.hidden = !nativePicker;
    });

    renderDevice(snap.device);
    renderInputs(snap.inputs);

    $("export-path").value = s.export_path || "";
    $("opt-save-to-input").checked = Boolean(s.is_save_to_input_path);
    populateSelect($("save-format"), ch.formats, s.save_format);
    populateSelect($("wav-type"), ch.wav_types, s.wav_type_set);
    populateSelect($("mp3-bitrate"), ch.mp3_bitrates, s.mp3_bit_set);
    renderFormatVisibility();

    populateSelect($("process-method"), ch.methods, s.chosen_process_method);
    populateSelect($("ensemble-stem"), ch.ensemble_stems, ch.ensemble_stems[0]);
    populateSelect($("ensemble-algo"), ch.ensemble_algorithms, ch.ensemble_algorithms[0]);
    renderMethodControls();

    $("opt-gpu").checked = Boolean(s.is_gpu_conversion);
    $("opt-primary-only").checked = Boolean(s.is_primary_stem_only);
    $("opt-secondary-only").checked = Boolean(s.is_secondary_stem_only);
    $("opt-normalize").checked = Boolean(s.is_normalization);
    $("opt-sample-mode").checked = Boolean(s.model_sample_mode);
    $("sample-seconds").value = s.model_sample_mode_duration || "30";
    $("opt-tta").checked = Boolean(s.is_tta);

    populateSelect($("mdx-segment"), ch.mdx_segments, s.mdx_segment_size);
    populateSelect($("mdx-overlap"), ch.mdx_overlaps, s.overlap_mdx);
    populateSelect($("batch-size"), ch.batch_sizes, s.batch_size);
    populateSelect($("vr-window"), ch.vr_windows, s.window_size);
    $("vr-aggression").value = s.aggression_setting || "5";
    populateSelect($("demucs-stems"), ch.demucs_stems, s.demucs_stems);
    $("demucs-segment").value = s.segment || "Default";
    $("demucs-overlap").value = s.overlap || "0.25";
    $("demucs-shifts").value = s.shifts || "2";

    // Tools
    populateSelect($("tool-select"), ch.audio_tools, ch.audio_tools[0]);
    populateSelect($("tool-manual-algo"), ch.manual_ensemble_algorithms, s.choose_algorithm);
    $("tool-stretch-rate").value = s.time_stretch_rate || "1.0";
    $("tool-pitch-semi").value = s.semitone_shift || "0";
    renderToolControls();

    // Paths & a11y
    $("info-models-dir").textContent = snap.paths.models_dir;
    $("info-user-data-dir").textContent = snap.paths.user_data_dir;
    $("info-export-dir").textContent = snap.paths.export_path;
    applyContrastAndMotion(s);

    $("console-output").textContent = snap.console || "";
    renderJobStatus(snap.job);
    renderDownloadStatus(snap.download);
    renderResults(snap.results);
  }

  async function saveSetting(patch, announceSaved = false) {
    try {
      const res = await apiPost("/api/settings", patch);
      if (state.snapshot && res.settings) {
        state.snapshot.settings = res.settings;
        $("info-export-dir").textContent = res.settings.export_path;
        applyContrastAndMotion(res.settings);
      }
      if (announceSaved) showBanner(t("msg_settings_saved"), "success");
    } catch (err) {
      showBanner(err.message, "error");
    }
  }

  // ---- SSE Live Updates ----
  function connectEvents() {
    if (state.eventSource) state.eventSource.close();
    const es = new EventSource("/api/events");
    state.eventSource = es;

    const shouldAnnounce = () => Boolean(state.snapshot && state.snapshot.settings.is_screen_reader_announcements);

    es.addEventListener("device", (ev) => {
      const info = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.device = info;
      renderDevice(info);
    });

    es.addEventListener("inputs", (ev) => {
      const data = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.inputs = data.inputs;
      renderInputs(data.inputs);
    });

    es.addEventListener("console", (ev) => {
      const data = JSON.parse(ev.data);
      const box = $("console-output");
      box.textContent += data.text;
      box.scrollTop = box.scrollHeight;
    });

    es.addEventListener("job_start", (ev) => {
      const job = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.job = job;
      $("console-output").textContent = "";
      renderJobStatus(job);
      if (shouldAnnounce()) announce(job.message || t("job_running", { pct: 0 }));
    });

    es.addEventListener("job_progress", (ev) => {
      const job = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.job = job;
      renderJobStatus(job);
      if (job.milestone && shouldAnnounce()) {
        announce(t("msg_milestone", { pct: job.milestone }));
      }
    });

    es.addEventListener("job_done", (ev) => {
      const job = JSON.parse(ev.data);
      if (state.snapshot) {
        state.snapshot.job = job;
        if (job.result && job.result.tracks && job.result.tracks.length) {
          state.snapshot.results.unshift(job.result);
          renderResults(state.snapshot.results);
        }
      }
      renderJobStatus(job);
      showBanner(t("job_done", { count: job.written_count || 0, elapsed: job.elapsed || 0 }), "success");
    });

    es.addEventListener("job_cancelled", (ev) => {
      const job = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.job = job;
      renderJobStatus(job);
      showBanner(t("job_cancelled"));
    });

    es.addEventListener("job_error", (ev) => {
      const job = JSON.parse(ev.data);
      if (state.snapshot) state.snapshot.job = job;
      renderJobStatus(job);
      showBanner(t("job_error", { error: job.error || "" }), "error");
    });

    es.addEventListener("download_start", (ev) => {
      const dl = JSON.parse(ev.data);
      renderDownloadStatus(dl);
      const total = Number(dl.queue_total) || 1;
      const idx = Number(dl.queue_index) || 1;
      showBanner(
        total > 1
          ? t("dl_started_batch", { idx, total, name: dl.name })
          : t("dl_started", { name: dl.name })
      );
    });

    es.addEventListener("download_progress", (ev) => {
      const dl = JSON.parse(ev.data);
      renderDownloadStatus(dl);
      if (dl.milestone && shouldAnnounce()) {
        announce(t("msg_milestone", { pct: dl.milestone }));
      }
    });

    es.addEventListener("download_item_done", (ev) => {
      const dl = JSON.parse(ev.data);
      state.selectedDownloadKeys.delete(dl.entry_key);
      if (state.catalog) {
        const item = state.catalog.entries.find((e) => e.key === dl.entry_key);
        if (item) item.installed = true;
      }
      renderDownloadStatus(dl);
      const total = Number(dl.queue_total) || 1;
      if (total > 1 && shouldAnnounce()) {
        announce(t("dl_item_done", { idx: dl.queue_index || 1, total, name: dl.name }));
      }
    });

    es.addEventListener("download_done", (ev) => {
      const dl = JSON.parse(ev.data);
      const completed = dl.completed_keys || (dl.entry_key ? [dl.entry_key] : []);
      for (const k of completed) {
        state.selectedDownloadKeys.delete(k);
        if (state.catalog) {
          const item = state.catalog.entries.find((e) => e.key === k);
          if (item) item.installed = true;
        }
      }
      renderDownloadStatus(dl);
      const total = Number(dl.queue_total) || 1;
      if (total > 1) {
        showBanner(
          t("dl_done_batch", {
            ok: dl.completed_count ?? completed.length,
            fail: dl.failed_count ?? (dl.failed_items ? dl.failed_items.length : 0)
          }),
          "success"
        );
      } else {
        showBanner(t("dl_done", { name: dl.name }), "success");
      }
    });

    es.addEventListener("download_cancelled", (ev) => {
      const dl = JSON.parse(ev.data);
      renderDownloadStatus(dl);
      showBanner(t("dl_cancelled"));
    });

    es.addEventListener("download_error", (ev) => {
      const dl = JSON.parse(ev.data);
      renderDownloadStatus(dl);
      showBanner(t("dl_error", { error: dl.error || "" }), "error");
    });

    es.addEventListener("models_updated", (ev) => {
      const models = JSON.parse(ev.data);
      if (state.snapshot) {
        state.snapshot.models = models;
        renderMethodControls();
        renderToolControls();
      }
    });
  }

  // ---- Wire up DOM events ----
  function bindEvents() {
    // Navigation buttons
    document.querySelectorAll(".nav-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchPanel(btn.dataset.panel, true));
    });

    // Native button triggers for hidden file inputs (single clean Tab stop for VoiceOver)
    $("btn-upload-files").addEventListener("click", () => $("upload-input").click());
    $("btn-upload-file-a").addEventListener("click", () => $("upload-file-a").click());
    $("btn-upload-file-b").addEventListener("click", () => $("upload-file-b").click());

    // Language switcher
    $("lang-select").addEventListener("change", (ev) => {
      state.lang = ev.target.value;
      localStorage.setItem("uvr_lang", state.lang);
      applyI18n();
      announce(state.lang === "zh-Hant" ? "已切換為繁體中文介面。" : "Switched interface language to English.");
    });

    // High-contrast header toggle
    $("btn-contrast").addEventListener("click", () => {
      const next = !(state.snapshot && state.snapshot.settings.is_high_contrast_outlines);
      saveSetting({ is_high_contrast_outlines: next });
    });

    // File pickers & uploads
    const handlePickFiles = async () => {
      try {
        const res = await apiPost("/api/pick-files", {});
        if (!res.ok) {
          showBanner(res.error || "Picker unavailable", "error");
          return;
        }
        state.snapshot.inputs = res.inputs;
        renderInputs(res.inputs);
        if (res.added && res.added.length) {
          showBanner(t("msg_inputs_added", { count: res.inputs.length }), "success");
        } else {
          announce(t("msg_picker_cancelled"));
        }
      } catch (err) {
        showBanner(err.message, "error");
      }
    };
    $("btn-pick-files").addEventListener("click", handlePickFiles);
    $("btn-tool-pick-files").addEventListener("click", handlePickFiles);

    $("upload-input").addEventListener("change", async (ev) => {
      const files = Array.from(ev.target.files || []);
      for (const f of files) {
        try {
          const res = await uploadFile(f, true);
          state.snapshot.inputs = res.inputs;
          renderInputs(res.inputs);
        } catch (err) {
          showBanner(err.message, "error");
        }
      }
      if (files.length) showBanner(t("msg_inputs_added", { count: state.snapshot.inputs.length }), "success");
      ev.target.value = "";
    });

    $("btn-add-path").addEventListener("click", async () => {
      const val = $("manual-input-path").value.trim();
      if (!val) return;
      try {
        const res = await apiPost("/api/inputs", { action: "add", paths: [val] });
        state.snapshot.inputs = res.inputs;
        renderInputs(res.inputs);
        $("manual-input-path").value = "";
        showBanner(t("msg_inputs_added", { count: res.inputs.length }), "success");
      } catch (err) {
        showBanner(err.message, "error");
      }
    });

    $("btn-clear-inputs").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/inputs", { action: "clear" });
        state.snapshot.inputs = res.inputs;
        renderInputs(res.inputs);
        showBanner(t("msg_inputs_cleared"));
      } catch (err) {
        showBanner(err.message, "error");
      }
    });

    // Output folder & format
    $("btn-save-export").addEventListener("click", async () => {
      const p = $("export-path").value.trim();
      if (!p) return;
      await saveSetting({ export_path: p });
      showBanner(t("msg_export_updated", { path: state.snapshot.settings.export_path }), "success");
    });

    $("btn-pick-folder").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/pick-folder", {});
        if (!res.ok) {
          showBanner(res.error || "Picker unavailable", "error");
          return;
        }
        $("export-path").value = res.export_path;
        state.snapshot.settings.export_path = res.export_path;
        $("info-export-dir").textContent = res.export_path;
        showBanner(t("msg_export_updated", { path: res.export_path }), "success");
      } catch (err) {
        showBanner(err.message, "error");
      }
    });

    const openFolder = async (kind) => {
      try {
        await apiPost("/api/open-folder", { kind });
      } catch (err) {
        showBanner(err.message, "error");
      }
    };
    $("btn-open-export").addEventListener("click", () => openFolder("export"));
    $("btn-open-results-folder").addEventListener("click", () => openFolder("export"));
    $("btn-open-models-folder").addEventListener("click", () => openFolder("models"));
    $("btn-settings-open-models").addEventListener("click", () => openFolder("models"));
    $("btn-settings-open-data").addEventListener("click", () => openFolder("user_data"));
    $("btn-settings-open-export").addEventListener("click", () => openFolder("export"));

    $("opt-save-to-input").addEventListener("change", (e) => saveSetting({ is_save_to_input_path: e.target.checked }));
    $("save-format").addEventListener("change", (e) => {
      renderFormatVisibility();
      saveSetting({ save_format: e.target.value });
    });
    $("wav-type").addEventListener("change", (e) => saveSetting({ wav_type_set: e.target.value }));
    $("mp3-bitrate").addEventListener("change", (e) => saveSetting({ mp3_bit_set: e.target.value }));

    // Method & models
    $("process-method").addEventListener("change", (e) => {
      saveSetting({ chosen_process_method: e.target.value });
      renderMethodControls();
    });
    $("single-model").addEventListener("change", (e) => {
      const method = $("process-method").value;
      const key = method === "VR Architecture" ? "vr_model" : method === "Demucs" ? "demucs_model" : "mdx_net_model";
      saveSetting({ [key]: e.target.value });
    });
    $("btn-refresh-models").addEventListener("click", async () => {
      try {
        const models = await apiGet("/api/models?refresh=1");
        state.snapshot.models = models;
        renderMethodControls();
        renderToolControls();
        showBanner(t("msg_models_refreshed"), "success");
      } catch (err) {
        showBanner(err.message, "error");
      }
    });
    $("btn-jump-download").addEventListener("click", () => switchPanel("panel-download", true));

    // Quick & advanced options
    $("opt-gpu").addEventListener("change", (e) => saveSetting({ is_gpu_conversion: e.target.checked }));
    $("opt-primary-only").addEventListener("change", (e) => {
      if (e.target.checked) $("opt-secondary-only").checked = false;
      saveSetting({ is_primary_stem_only: e.target.checked, is_secondary_stem_only: $("opt-secondary-only").checked });
    });
    $("opt-secondary-only").addEventListener("change", (e) => {
      if (e.target.checked) $("opt-primary-only").checked = false;
      saveSetting({ is_secondary_stem_only: e.target.checked, is_primary_stem_only: $("opt-primary-only").checked });
    });
    $("opt-normalize").addEventListener("change", (e) => saveSetting({ is_normalization: e.target.checked }));
    $("opt-sample-mode").addEventListener("change", (e) => saveSetting({ model_sample_mode: e.target.checked }));
    $("sample-seconds").addEventListener("change", (e) => saveSetting({ model_sample_mode_duration: Number(e.target.value) || 30 }));
    $("opt-tta").addEventListener("change", (e) => saveSetting({ is_tta: e.target.checked }));
    $("mdx-segment").addEventListener("change", (e) => saveSetting({ mdx_segment_size: e.target.value }));
    $("mdx-overlap").addEventListener("change", (e) => saveSetting({ overlap_mdx: e.target.value }));
    $("batch-size").addEventListener("change", (e) => saveSetting({ batch_size: e.target.value }));
    $("vr-window").addEventListener("change", (e) => saveSetting({ window_size: e.target.value }));
    $("vr-aggression").addEventListener("change", (e) => saveSetting({ aggression_setting: e.target.value }));
    $("demucs-stems").addEventListener("change", (e) => saveSetting({ demucs_stems: e.target.value }));
    $("demucs-segment").addEventListener("change", (e) => saveSetting({ segment: e.target.value }));
    $("demucs-overlap").addEventListener("change", (e) => saveSetting({ overlap: e.target.value }));
    $("demucs-shifts").addEventListener("change", (e) => saveSetting({ shifts: e.target.value }));

    // Start & Stop separation
    $("btn-start-separate").addEventListener("click", async () => {
      const method = $("process-method").value;
      const body = { process_method: method };
      if (method === "Ensemble Mode") {
        body.ensemble = {
          main_stem: $("ensemble-stem").value,
          algorithm: $("ensemble-algo").value,
          selected_models: Array.from(state.ensembleSelected)
        };
      }
      try {
        await apiPost("/api/separate", body);
      } catch (err) {
        showBanner(err.message, "error");
      }
    });

    const handleStopJob = async () => {
      try {
        await apiPost("/api/stop", {});
      } catch (err) {
        showBanner(err.message, "error");
      }
    };
    $("btn-stop-job").addEventListener("click", handleStopJob);
    $("btn-stop-tool").addEventListener("click", handleStopJob);

    // Download Center filters & batch selection
    $("dl-search").addEventListener("input", () => { state.catalogLimit = 120; renderCatalogTable(); });
    $("dl-arch").addEventListener("change", () => { state.catalogLimit = 120; renderCatalogTable(); });
    $("dl-installed-filter").addEventListener("change", () => { state.catalogLimit = 120; renderCatalogTable(); });
    $("btn-refresh-catalog").addEventListener("click", () => loadCatalog(true));
    $("btn-dl-select-all").addEventListener("click", () => {
      const filtered = getFilteredCatalogEntries();
      const statusFilter = $("dl-installed-filter").value || "all";
      const targets =
        statusFilter === "installed"
          ? filtered
          : filtered.filter((e) => !e.installed);
      const list = targets.length ? targets : filtered;
      for (const e of list) state.selectedDownloadKeys.add(e.key);
      renderCatalogTable();
      announce(t("dl_selected_all", { count: state.selectedDownloadKeys.size }));
    });
    $("btn-dl-clear-selection").addEventListener("click", () => {
      state.selectedDownloadKeys.clear();
      renderCatalogTable();
      announce(t("dl_cleared_selection"));
    });
    $("btn-dl-start-selected").addEventListener("click", async () => {
      const keys = Array.from(state.selectedDownloadKeys);
      if (!keys.length) return;
      try {
        await apiPost("/api/download", { keys });
      } catch (err) {
        showBanner(err.message, "error");
      }
    });
    $("btn-stop-download").addEventListener("click", async () => {
      try {
        await apiPost("/api/download/stop", {});
      } catch (err) {
        showBanner(err.message, "error");
      }
    });
    $("btn-dl-show-more").addEventListener("click", () => {
      state.catalogLimit += 120;
      renderCatalogTable();
    });

    // Audio Tools
    $("tool-select").addEventListener("change", renderToolControls);
    $("btn-tool-goto-inputs").addEventListener("click", () => switchPanel("panel-separate", true));

    const bindSinglePicker = (btnId, inputId, uploadId) => {
      $(btnId).addEventListener("click", async () => {
        try {
          const res = await apiPost("/api/pick-file", {});
          if (!res.ok) {
            showBanner(res.error || "Picker unavailable", "error");
            return;
          }
          if (res.path) {
            $(inputId).value = res.path;
            announce(basename(res.path));
          } else {
            announce(t("msg_picker_cancelled"));
          }
        } catch (err) {
          showBanner(err.message, "error");
        }
      });
      $(uploadId).addEventListener("change", async (ev) => {
        const f = ev.target.files && ev.target.files[0];
        if (!f) return;
        try {
          const res = await uploadFile(f, false);
          $(inputId).value = res.path;
          announce(basename(res.path));
        } catch (err) {
          showBanner(err.message, "error");
        }
        ev.target.value = "";
      });
    };
    bindSinglePicker("btn-pick-file-a", "tool-file-a", "upload-file-a");
    bindSinglePicker("btn-pick-file-b", "tool-file-b", "upload-file-b");

    $("tool-stretch-rate").addEventListener("change", (e) => saveSetting({ time_stretch_rate: Number(e.target.value) || 1.0 }));
    $("tool-pitch-semi").addEventListener("change", (e) => saveSetting({ semitone_shift: e.target.value }));
    $("tool-manual-algo").addEventListener("change", (e) => saveSetting({ choose_algorithm: e.target.value }));
    $("tool-model-select").addEventListener("change", (e) => {
      const cfg = TOOL_MODEL_CONFIG[$("tool-select").value];
      if (cfg) saveSetting({ [cfg.settingKey]: e.target.value });
    });

    $("btn-run-tool").addEventListener("click", async () => {
      const tool = $("tool-select").value;
      const body = { tool };
      if ((state.snapshot.choices.dual_tools || []).includes(tool)) {
        body.file_a = $("tool-file-a").value.trim();
        body.file_b = $("tool-file-b").value.trim();
      }
      try {
        await apiPost("/api/tools/run", body);
      } catch (err) {
        showBanner(err.message, "error");
      }
    });

    // Accessibility settings & reset
    $("opt-sr-announce").addEventListener("change", (e) => saveSetting({ is_screen_reader_announcements: e.target.checked }, true));
    $("opt-high-contrast").addEventListener("change", (e) => saveSetting({ is_high_contrast_outlines: e.target.checked }, true));
    $("opt-reduce-motion").addEventListener("change", (e) => saveSetting({ is_reduce_motion: e.target.checked }, true));

    $("btn-reset-settings").addEventListener("click", () => {
      $("reset-confirm-bar").hidden = false;
      $("btn-reset-confirm").focus();
    });
    $("btn-reset-cancel").addEventListener("click", () => {
      $("reset-confirm-bar").hidden = true;
      $("btn-reset-settings").focus();
    });
    $("btn-reset-confirm").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/settings/reset", {});
        state.snapshot.settings = res.settings;
        hydrate(state.snapshot);
        $("reset-confirm-bar").hidden = true;
        showBanner(t("msg_settings_reset"), "success");
      } catch (err) {
        showBanner(err.message, "error");
      }
    });
  }

  // ---- Boot ----
  async function init() {
    bindEvents();
    applyI18n();
    try {
      const snap = await apiGet("/api/state");
      hydrate(snap);
      applyI18n();
      connectEvents();
    } catch (err) {
      showBanner(err.message, "error");
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
