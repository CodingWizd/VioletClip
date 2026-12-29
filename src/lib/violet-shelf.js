// Static markup from the supplied VioletClip companion. User text is escaped in renderClips and renderSnippets.
const markup = "\n  <!-- Adaptive Multi-Form-Factor Shell (Phone -> Laptop -> Desktop -> TV) -->\n  <div class=\"w-full min-h-screen flex flex-col md:flex-row bg-[#20152F]/65\">\n\n    <!-- Desktop / Laptop / TV Left Sidebar (Hidden on Phone < md) -->\n    <aside class=\"hidden md:flex md:flex-col md:w-60 lg:w-64 2xl:w-72 shrink-0 bg-[#180F26]/95 border-r border-[#493366]/60 p-4 sticky top-0 h-screen justify-between\">\n      <div class=\"space-y-5\">\n        <div class=\"flex items-center gap-3\">\n          <div class=\"w-10 h-10 rounded-xl bg-gradient-to-br from-[#7854A3] to-[#493366] border border-[#E3C8FA]/40 flex items-center justify-center shadow-lg shrink-0\">\n            <svg aria-hidden=\"true\" class=\"w-5 h-5 text-[#F8C870]\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect width=\"8\" height=\"4\" x=\"8\" y=\"2\" rx=\"1\" ry=\"1\"/><path d=\"M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2\"/><path d=\"M12 11h4\"/><path d=\"M12 16h4\"/><path d=\"M8 11h.01\"/><path d=\"M8 16h.01\"/></svg>\n          </div>\n          <div class=\"min-w-0\">\n            <div class=\"text-base font-bold text-white leading-tight truncate\">VioletClip</div>\n            <div id=\"formFactorBadge\" class=\"text-[11px] text-[#F8C870] font-medium truncate\">Desktop Layout</div>\n          </div>\n        </div>\n\n        <nav class=\"space-y-1.5\" aria-label=\"Primary Sidebar Navigation\">\n          <button data-tab=\"shelf\" type=\"button\" class=\"side-nav-btn w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-[#F8C870] bg-[#2C1D40] border border-[#7854A3]/60 transition\">\n            <svg aria-hidden=\"true\" class=\"w-4 h-4 shrink-0\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z\"/><path d=\"M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12\"/><path d=\"M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17\"/></svg>\n            <span>Clipboard Shelf</span>\n            <span class=\"ml-auto text-[10px] opacity-60\">1</span>\n          </button>\n          <button data-tab=\"snippets\" type=\"button\" class=\"side-nav-btn w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-[#AD8BD6] hover:bg-[#2C1D40]/70 border border-transparent transition\">\n            <svg aria-hidden=\"true\" class=\"w-4 h-4 shrink-0\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z\"/><path d=\"M20 2v4\"/><path d=\"M22 4h-4\"/><circle cx=\"4\" cy=\"20\" r=\"2\"/></svg>\n            <span>Snippet Vault</span>\n            <span class=\"ml-auto text-[10px] opacity-60\">2</span>\n          </button>\n          <button data-tab=\"send\" type=\"button\" class=\"side-nav-btn w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-[#AD8BD6] hover:bg-[#2C1D40]/70 border border-transparent transition\">\n            <svg aria-hidden=\"true\" class=\"w-4 h-4 shrink-0\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M8 12h8\"/><path d=\"M12 8v8\"/></svg>\n            <span>Quick Send</span>\n            <span class=\"ml-auto text-[10px] opacity-60\">3</span>\n          </button>\n          <button data-tab=\"sync\" type=\"button\" class=\"side-nav-btn w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-[#AD8BD6] hover:bg-[#2C1D40]/70 border border-transparent transition\">\n            <svg aria-hidden=\"true\" class=\"w-4 h-4 shrink-0\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z\"/></svg>\n            <span>Base44 Sync</span>\n            <span class=\"ml-auto text-[10px] opacity-60\">4</span>\n          </button>\n        </nav>\n      </div>\n\n      <div class=\"glass-card rounded-xl p-3 space-y-1.5 text-[11px] text-[#AD8BD6]\">\n        <div class=\"font-semibold text-[#E3C8FA] flex items-center gap-1.5\">\n          <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5 text-[#F8C870]\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M18 8V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h8\"/><path d=\"M10 19v-3.96 3.15\"/><path d=\"M7 19h5\"/><rect width=\"6\" height=\"10\" x=\"16\" y=\"12\" rx=\"2\"/></svg>\n          <span>Shortcuts &amp; TV Remote</span>\n        </div>\n        <p><code class=\"text-[#F8C870]\">/</code> Search · <code class=\"text-[#F8C870]\">1-4</code> Tabs</p>\n        <p><code class=\"text-[#F8C870]\">Arrows</code> Navigate · <code class=\"text-[#F8C870]\">Enter</code> Copy</p>\n      </div>\n    </aside>\n\n    <!-- Main Adaptive Content Column -->\n    <div class=\"flex-1 flex flex-col min-w-0\">\n\n      <!-- iPadOS Notice Banner (Hidden on iPhone, Android, Windows, TV) -->\n      <div id=\"ipadBanner\" class=\"hidden bg-[#5A2A48] text-[#F8C870] text-xs px-4 py-2.5 border-b border-[#AD8BD6]/30 flex items-center justify-between gap-2\">\n        <span>iPadOS detected — cloud sync is scoped to iPhone (iOS), Android, Windows 11, and TVs.</span>\n        <button id=\"dismissIpadBtn\" type=\"button\" class=\"underline font-semibold shrink-0\">Hide</button>\n      </div>\n\n      <!-- Top Header -->\n      <header class=\"sticky top-0 z-20 px-4 md:px-6 pt-3.5 pb-3 bg-[#1A1028]/95 backdrop-blur-md border-b border-[#493366]/60\">\n        <div class=\"max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2.5\">\n          <div class=\"flex items-center gap-2.5 min-w-0\">\n            <div class=\"md:hidden w-9 h-9 rounded-xl bg-gradient-to-br from-[#7854A3] to-[#493366] border border-[#E3C8FA]/40 flex items-center justify-center shadow-lg shrink-0\">\n              <svg aria-hidden=\"true\" class=\"w-5 h-5 text-[#F8C870]\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect width=\"8\" height=\"4\" x=\"8\" y=\"2\" rx=\"1\" ry=\"1\"/><path d=\"M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2\"/><path d=\"M12 11h4\"/><path d=\"M12 16h4\"/><path d=\"M8 11h.01\"/><path d=\"M8 16h.01\"/></svg>\n            </div>\n            <div class=\"min-w-0\">\n              <h1 class=\"text-base md:text-lg font-bold tracking-tight text-white leading-tight truncate\">VioletClip</h1>\n              <p id=\"syncBadge\" class=\"text-[11px] md:text-xs text-[#AD8BD6] truncate\">Saved in this browser · Sync for backup</p>\n            </div>\n          </div>\n\n          <div class=\"flex items-center gap-1.5 shrink-0\">\n            <button id=\"tvModeBtn\" type=\"button\" title=\"Toggle 10-Foot TV / Big-Screen Mode\"\n              class=\"px-2.5 py-1.5 rounded-lg text-xs font-semibold border border-[#493366] bg-[#2C1D40] text-[#E3C8FA] flex items-center gap-1 transition\">\n              <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m17 2-5 5-5-5\"/><rect width=\"20\" height=\"15\" x=\"2\" y=\"7\" rx=\"2\"/></svg>\n              <span class=\"hidden sm:inline\">TV Mode</span>\n            </button>\n            <button id=\"stripToggleBtn\" type=\"button\" title=\"Toggle Smart Hyperlink Stripper on Copy\"\n              class=\"px-2.5 py-1.5 rounded-lg text-xs font-semibold border border-[#493366] bg-[#2C1D40] text-[#E3C8FA] flex items-center gap-1 transition\">\n              <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m18.84 12.25 1.72-1.71h-.02a5.004 5.004 0 0 0-.12-7.07 5.006 5.006 0 0 0-6.95 0l-1.72 1.71\"/><path d=\"m5.17 11.75-1.71 1.71a5.004 5.004 0 0 0 .12 7.07 5.006 5.006 0 0 0 6.95 0l1.71-1.71\"/><line x1=\"8\" x2=\"8\" y1=\"2\" y2=\"5\"/><line x1=\"2\" x2=\"5\" y1=\"8\" y2=\"8\"/><line x1=\"16\" x2=\"16\" y1=\"19\" y2=\"22\"/><line x1=\"19\" x2=\"22\" y1=\"16\" y2=\"16\"/></svg>\n              <span>No Links</span>\n            </button>\n            <button id=\"quickSyncBtn\" type=\"button\" title=\"Pull &amp; Merge from Base44\"\n              class=\"p-2 rounded-lg border border-[#493366] bg-[#2C1D40] text-[#F8C870] hover:bg-[#3A2754] transition\">\n              <svg aria-hidden=\"true\" class=\"w-4 h-4\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8\"/><path d=\"M21 3v5h-5\"/><path d=\"M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16\"/><path d=\"M8 16H3v5\"/></svg>\n            </button>\n          </div>\n        </div>\n\n        <!-- Search Input (Shown on Shelf & Snippets tabs) -->\n        <div id=\"searchWrap\" class=\"max-w-7xl mx-auto mt-3 relative\">\n          <svg aria-hidden=\"true\" class=\"w-4 h-4 text-[#AD8BD6] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m21 21-4.34-4.34\"/><circle cx=\"11\" cy=\"11\" r=\"8\"/></svg>\n          <input id=\"searchInput\" type=\"search\" placeholder=\"Search clips, Wispr Flow, snippets... (press /)\"\n            class=\"w-full pl-9 pr-3 py-2 rounded-xl bg-[#2C1D40] border border-[#493366] text-sm text-[#E3C8FA] placeholder-[#AD8BD6]/60 focus:outline-none focus:border-[#AD8BD6]\" />\n        </div>\n      </header>\n\n      <!-- Main Scrollable Content -->\n      <main class=\"flex-1 px-4 md:px-6 pt-4 pb-24 md:pb-8 overflow-x-hidden\">\n        <div class=\"max-w-7xl mx-auto space-y-4\">\n\n          <!-- TAB 1: CLIPBOARD SHELF -->\n          <section id=\"view-shelf\" class=\"space-y-3.5\">\n            <!-- Board Pills + Device Filter Row -->\n            <div class=\"flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2.5\">\n              <div id=\"boardPills\" class=\"flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-0.5\"></div>\n              <div class=\"flex items-center justify-between sm:justify-end gap-3 text-xs text-[#AD8BD6] shrink-0\">\n                <div class=\"flex items-center gap-1.5\">\n                  <span>Device:</span>\n                  <select id=\"deviceFilter\" class=\"bg-[#2C1D40] border border-[#493366] rounded-lg px-2 py-1 text-xs text-[#E3C8FA] focus:outline-none\">\n                    <option value=\"all\">All Devices</option>\n                    <option value=\"Windows 11\">Windows 11</option>\n                    <option value=\"Laptop\">Laptop</option>\n                    <option value=\"iPhone\">iPhone</option>\n                    <option value=\"Android\">Android</option>\n                    <option value=\"TV\">TV</option>\n                    <option value=\"Wispr Flow\">Wispr Flow</option>\n                  </select>\n                </div>\n                <span id=\"clipCountLbl\" class=\"font-medium\">0 clips</span>\n              </div>\n            </div>\n\n            <!-- Adaptive Grid: 1 col Phone -> 2 col Laptop/Desktop -> 3 col Wide/TV -->\n            <div id=\"clipsList\" class=\"grid grid-cols-1 lg:grid-cols-2 2xl:grid-cols-3 gap-3\"></div>\n          </section>\n\n          <!-- TAB 2: SNIPPET VAULT -->\n          <section id=\"view-snippets\" class=\"hidden space-y-3.5\">\n            <div class=\"flex items-center justify-between gap-2\">\n              <p class=\"text-xs md:text-sm text-[#AD8BD6]\">Supports <code class=\"text-[#F8C870]\">{{date}}</code>, <code class=\"text-[#F8C870]\">{{time}}</code>, <code class=\"text-[#F8C870]\">{{datetime}}</code></p>\n              <button id=\"openNewSnippetBtn\" type=\"button\" class=\"gold-btn tv-btn text-xs px-3.5 py-2 rounded-lg flex items-center gap-1 shrink-0\">\n                <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M5 12h14\"/><path d=\"M12 5v14\"/></svg>\n                <span>New Snippet</span>\n              </button>\n            </div>\n            <div id=\"snippetsList\" class=\"grid grid-cols-1 lg:grid-cols-2 2xl:grid-cols-3 gap-3\"></div>\n          </section>\n\n          <!-- TAB 3: QUICK SEND (ANY DEVICE TO CLOUD) -->\n          <section id=\"view-send\" class=\"hidden\">\n            <div class=\"max-w-2xl mx-auto glass-card rounded-2xl p-4 md:p-6 space-y-3.5\">\n              <div class=\"flex items-center justify-between\">\n                <h2 class=\"text-sm md:text-base font-bold text-white flex items-center gap-1.5\">\n                  <svg aria-hidden=\"true\" class=\"w-4 h-4 text-[#F8C870]\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z\"/><path d=\"m21.854 2.147-10.94 10.939\"/></svg>\n                  Quick Clip to Shelf\n                </h2>\n                <button id=\"pasteFromPhoneBtn\" type=\"button\" class=\"text-xs px-3 py-1.5 rounded-lg bg-[#3A2754] border border-[#7854A3] text-[#E3C8FA] hover:bg-[#493366]\">\n                  Paste Clipboard\n                </button>\n              </div>\n              <textarea id=\"quickText\" rows=\"5\" placeholder=\"Type or paste a link, note, code snippet, or Wispr Flow dictation...\"\n                class=\"w-full p-3 rounded-xl bg-[#1A1028] border border-[#493366] text-sm tv-text-body text-[#E3C8FA] placeholder-[#AD8BD6]/50 focus:outline-none focus:border-[#AD8BD6] resize-none\"></textarea>\n\n              <div class=\"grid grid-cols-1 sm:grid-cols-2 gap-2.5\">\n                <div>\n                  <label class=\"block text-[11px] text-[#AD8BD6] mb-1\">Board</label>\n                  <select id=\"quickBoard\" class=\"w-full bg-[#1A1028] border border-[#493366] rounded-xl px-2.5 py-2 text-xs text-[#E3C8FA]\">\n                    <option value=\"General\">General</option>\n                    <option value=\"Wispr Flow\">Wispr Flow</option>\n                    <option value=\"School\">School</option>\n                    <option value=\"Code\">Code</option>\n                    <option value=\"Media\">Media</option>\n                  </select>\n                </div>\n                <div>\n                  <label class=\"block text-[11px] text-[#AD8BD6] mb-1\">Device Tag</label>\n                  <select id=\"quickDevice\" class=\"w-full bg-[#1A1028] border border-[#493366] rounded-xl px-2.5 py-2 text-xs text-[#E3C8FA]\">\n                    <option value=\"iPhone\">iPhone</option>\n                    <option value=\"Android\">Android</option>\n                    <option value=\"Windows 11\">Windows 11</option>\n                    <option value=\"Laptop\">Laptop</option>\n                    <option value=\"TV\">TV</option>\n                  </select>\n                </div>\n              </div>\n\n              <label class=\"flex items-center gap-2 text-xs text-[#E3C8FA] cursor-pointer select-none\">\n                <input id=\"quickStripChk\" type=\"checkbox\" checked class=\"accent-[#7854A3] w-4 h-4 rounded\" />\n                <span>Strip inline article hyperlinks (keep standalone URLs &amp; dev/school links)</span>\n              </label>\n\n              <button id=\"sendQuickBtn\" type=\"button\" class=\"w-full gold-btn tv-btn py-2.5 rounded-xl text-sm flex items-center justify-center gap-2 shadow-lg\">\n                <svg aria-hidden=\"true\" class=\"w-4 h-4\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 13v8\"/><path d=\"M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242\"/><path d=\"m8 17 4-4 4 4\"/></svg>\n                <span>Save &amp; Sync Clip</span>\n              </button>\n            </div>\n          </section>\n\n          <!-- TAB 4: BASE44 CLOUD SYNC & PORTABILITY -->\n          <section id=\"view-sync\" class=\"hidden\"><div class=\"glass-card p-5 rounded-2xl mb-4\"><h2 class=\"font-bold text-white\">My Base44 backup</h2><p class=\"text-sm my-2\" id=\"backupHelp\"></p><div class=\"flex flex-wrap gap-3\"><button type=\"button\" class=\"gold-btn rounded-xl px-4 py-2 text-sm\" id=\"saveShelf\">Back up shelf</button><button type=\"button\" class=\"rounded-xl px-4 py-2 border border-[#7854A3] text-sm\" id=\"loadShelf\">Merge saved shelf</button></div><p role=\"status\" class=\"mt-2 text-xs text-[#F8C870]\" id=\"backupStatus\"></p></div>\n            <div class=\"grid grid-cols-1 lg:grid-cols-2 gap-4\">\n              <div class=\"glass-card rounded-2xl p-4 md:p-5 space-y-3\">\n                <h2 class=\"text-sm md:text-base font-bold text-white flex items-center gap-1.5\">\n                  <svg aria-hidden=\"true\" class=\"w-4 h-4 text-[#F8C870]\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z\"/></svg>\n                  Optional desktop sync\n                </h2>\n                <p class=\"text-xs text-[#AD8BD6] leading-relaxed\">\n                  Use a separately deployed VioletClip endpoint and key to share clips with Windows. Clips are saved in this browser. The key lasts until you reload. Only share the key with your own devices.\n                </p>\n\n                <div>\n                  <label class=\"block text-[11px] text-[#AD8BD6] mb-1\">Base44 Function URL</label>\n                  <input id=\"b44Url\" type=\"url\" placeholder=\"https://your-app.base44.app/functions/violetclipSync\"\n                    class=\"w-full px-3 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-xs text-[#E3C8FA] focus:outline-none focus:border-[#AD8BD6]\" />\n                </div>\n\n                <div class=\"grid grid-cols-3 gap-2\">\n                  <div>\n                    <label class=\"block text-[11px] text-[#AD8BD6] mb-1\">Header</label>\n                    <select id=\"b44AuthMode\" class=\"w-full px-2 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-xs text-[#E3C8FA]\">\n                      <option value=\"x-api-key\">x-api-key</option>\n                      <option value=\"bearer\">Bearer</option>\n\n                    </select>\n                  </div>\n                  <div class=\"col-span-2\">\n                    <label class=\"block text-[11px] text-[#AD8BD6] mb-1\">VIOLETCLIP_SYNC_KEY</label>\n                    <input id=\"b44Key\" type=\"password\" placeholder=\"Secret sync key\"\n                      class=\"w-full px-3 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-xs text-[#E3C8FA] focus:outline-none focus:border-[#AD8BD6]\" />\n                  </div>\n                </div>\n\n                <div class=\"grid grid-cols-2 gap-2 pt-1\">\n                  <button id=\"pullCloudBtn\" type=\"button\" class=\"gold-btn tv-btn py-2 rounded-xl text-xs flex items-center justify-center gap-1.5\">\n                    <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 13v8l-4-4\"/><path d=\"m12 21 4-4\"/><path d=\"M4.393 15.269A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.436 8.284\"/></svg>\n                    <span>Pull &amp; Merge</span>\n                  </button>\n                  <button id=\"pushCloudBtn\" type=\"button\" class=\"tv-btn py-2 rounded-xl text-xs font-semibold bg-[#3A2754] border border-[#7854A3] text-white hover:bg-[#493366] flex items-center justify-center gap-1.5\">\n                    <svg aria-hidden=\"true\" class=\"w-3.5 h-3.5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12 13v8\"/><path d=\"M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242\"/><path d=\"m8 17 4-4 4 4\"/></svg>\n                    <span>Push Snapshot</span>\n                  </button>\n                </div>\n                <p id=\"syncLog\" class=\"text-[11px] text-[#F8C870] min-h-[1rem]\"></p>\n              </div>\n\n              <div class=\"space-y-4\">\n                <!-- JSON Snapshot Import / Export -->\n                <div class=\"glass-card rounded-2xl p-4 md:p-5 space-y-2.5\">\n                  <h3 class=\"text-xs font-bold uppercase tracking-wider text-[#AD8BD6]\">Offline JSON Backup / Transfer</h3>\n                  <div class=\"grid grid-cols-2 gap-2\">\n                    <button id=\"exportJsonBtn\" type=\"button\" class=\"tv-btn py-2 rounded-xl text-xs font-semibold bg-[#2C1D40] border border-[#493366] text-[#E3C8FA] hover:bg-[#3A2754]\">\n                      Download JSON\n                    </button>\n                    <label tabindex=\"0\" class=\"tv-btn py-2 rounded-xl text-xs font-semibold bg-[#2C1D40] border border-[#493366] text-[#E3C8FA] hover:bg-[#3A2754] text-center cursor-pointer\">\n                      Import JSON\n                      <input id=\"importJsonInput\" type=\"file\" accept=\".json,application/json\" class=\"hidden\" />\n                    </label>\n                  </div>\n                </div>\n\n                <!-- iPhone & TV Quick Reference -->\n                <div class=\"glass-card rounded-2xl p-4 md:p-5 space-y-2\">\n                  <h3 class=\"text-xs font-bold uppercase tracking-wider text-[#AD8BD6]\">iPhone Shortcuts &amp; Smart TV Tips</h3>\n                  <div class=\"text-[11px] text-[#E3C8FA]/90 space-y-1.5\">\n                    <p><strong class=\"text-[#F8C870]\">iPhone Pull:</strong> <code class=\"break-all\">GET &lt;url&gt;?mode=latest&amp;format=text</code></p>\n                    <p><strong class=\"text-[#F8C870]\">iPhone Push:</strong> <code class=\"break-all\">POST &lt;url&gt;</code> with <code class=\"break-all\">{\"quick_clip\":\"...\",\"device\":\"iPhone\"}</code></p>\n                    <p><strong class=\"text-[#F8C870]\">Smart TV Browser:</strong> Toggle <strong>TV Mode</strong> for 10-foot typography and D-pad arrow navigation.</p>\n                  </div>\n                </div>\n              </div>\n            </div>\n          </section>\n\n        </div>\n      </main>\n    </div>\n\n    <!-- Bottom Phone Navigation Bar (Hidden on Laptop / Desktop / TV >= md) -->\n    <nav class=\"md:hidden fixed bottom-0 left-0 right-0 glass-bar z-30 safe-bottom\" aria-label=\"Mobile Bottom Navigation\">\n      <div class=\"grid grid-cols-4 px-2 pt-2 pb-1\">\n        <button data-tab=\"shelf\" type=\"button\" class=\"nav-btn flex flex-col items-center gap-0.5 py-1 rounded-xl text-[#F8C870]\">\n          <svg aria-hidden=\"true\" class=\"w-5 h-5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z\"/><path d=\"M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12\"/><path d=\"M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17\"/></svg>\n          <span class=\"text-[11px] font-semibold\">Shelf</span>\n        </button>\n        <button data-tab=\"snippets\" type=\"button\" class=\"nav-btn flex flex-col items-center gap-0.5 py-1 rounded-xl text-[#AD8BD6]\">\n          <svg aria-hidden=\"true\" class=\"w-5 h-5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z\"/><path d=\"M20 2v4\"/><path d=\"M22 4h-4\"/><circle cx=\"4\" cy=\"20\" r=\"2\"/></svg>\n          <span class=\"text-[11px] font-semibold\">Snippets</span>\n        </button>\n        <button data-tab=\"send\" type=\"button\" class=\"nav-btn flex flex-col items-center gap-0.5 py-1 rounded-xl text-[#AD8BD6]\">\n          <svg aria-hidden=\"true\" class=\"w-5 h-5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"M8 12h8\"/><path d=\"M12 8v8\"/></svg>\n          <span class=\"text-[11px] font-semibold\">Send</span>\n        </button>\n        <button data-tab=\"sync\" type=\"button\" class=\"nav-btn flex flex-col items-center gap-0.5 py-1 rounded-xl text-[#AD8BD6]\">\n          <svg aria-hidden=\"true\" class=\"w-5 h-5\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z\"/></svg>\n          <span class=\"text-[11px] font-semibold\">Sync</span>\n        </button>\n      </div>\n    </nav>\n\n    <!-- New Snippet Modal -->\n    <div id=\"snippetModal\" class=\"hidden fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-end sm:items-center justify-center p-3\">\n      <div class=\"w-full max-w-md glass-card rounded-2xl p-4 space-y-3 border border-[#AD8BD6]/50\">\n        <div class=\"flex items-center justify-between\">\n          <h3 class=\"text-sm font-bold text-white\">New Snippet</h3>\n          <button id=\"closeSnippetModalBtn\" type=\"button\" class=\"p-1 text-[#AD8BD6] hover:text-white\">\n            <svg aria-hidden=\"true\" class=\"w-4 h-4\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M18 6 6 18\"/><path d=\"m6 6 12 12\"/></svg>\n          </button>\n        </div>\n        <input id=\"snipTitle\" type=\"text\" placeholder=\"Title (e.g. Email Sign-Off)\"\n          class=\"w-full px-3 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-sm text-[#E3C8FA]\" />\n        <div class=\"grid grid-cols-2 gap-2\">\n          <input id=\"snipCategory\" type=\"text\" value=\"General\" placeholder=\"Category\"\n            class=\"w-full px-3 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-xs text-[#E3C8FA]\" />\n          <input id=\"snipKeyword\" type=\"text\" placeholder=\"Keyword (e.g. !sig)\"\n            class=\"w-full px-3 py-2 rounded-xl bg-[#1A1028] border border-[#493366] text-xs text-[#E3C8FA]\" />\n        </div>\n        <textarea id=\"snipContent\" rows=\"4\" placeholder=\"Snippet text... Use {{date}} or {{time}}\"\n          class=\"w-full p-3 rounded-xl bg-[#1A1028] border border-[#493366] text-sm text-[#E3C8FA] resize-none\"></textarea>\n        <div class=\"flex justify-end gap-2\">\n          <button id=\"cancelSnippetBtn\" type=\"button\" class=\"px-3.5 py-2 rounded-xl text-xs bg-[#2C1D40] border border-[#493366] text-[#E3C8FA]\">Cancel</button>\n          <button id=\"saveSnippetBtn\" type=\"button\" class=\"gold-btn px-4 py-2 rounded-xl text-xs\">Save Snippet</button>\n        </div>\n      </div>\n    </div>\n\n    <!-- Toast Notification -->\n    <div id=\"toast\" class=\"pointer-events-none fixed top-16 left-1/2 -translate-x-1/2 z-50 opacity-0 transition-opacity duration-200\">\n      <div id=\"toastText\" class=\"px-4 py-2 rounded-full bg-[#F8C870] text-[#20152F] text-xs font-bold shadow-xl\">Copied!</div>\n    </div>\n  </div>\n\n\n";

export function mountShelf(root, owner, actions) {
  root.innerHTML = markup;
  const STORAGE_KEY = "violetclip_mobile_state_v1:"+owner;
  const CONFIG_KEY = "violetclip_mobile_sync_cfg_v1:"+owner;
  const BOARDS = ["All", "General", "Wispr Flow", "School", "Code", "Media"];
  const KEEP_DOMAINS = ["github.com", "gitlab.com", "stackoverflow.com", "docs.google.com", "drive.google.com", "canvas.instructure.com", ".edu"];

  const DEFAULT_STATE = {
    activeTab: "shelf",
    activeBoard: "All",
    activeDevice: "all",
    stripLinks: true,
    tvMode: false,
    link_rules: {
      keep_standalone: true,
      keep_dev: true,
      keep_school_work: true,
      keep_files: true,
      keep_mailto_local: true,
      custom_domains: []
    },
    pinned_clips: [],
    snippets: []
  };

  let state = loadState();
  let syncCfg = loadSyncConfig();
  let toastTimer = null;

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        return { ...DEFAULT_STATE, ...parsed };
      }
    } catch { /* Local state can be unavailable in private mode. */ }
    return JSON.parse(JSON.stringify(DEFAULT_STATE));
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch { /* Local state can be unavailable in private mode. */ }
  }

  function loadSyncConfig() {
    try {
      const raw = localStorage.getItem(CONFIG_KEY);
      if (raw) return { ...JSON.parse(raw), apiKey: "" };
    } catch { /* Local state can be unavailable in private mode. */ }
    return { url: "", authMode: "x-api-key", apiKey: "" };
  }

  function saveSyncConfig() {
    try {
      localStorage.setItem(CONFIG_KEY, JSON.stringify({ url: syncCfg.url, authMode: syncCfg.authMode }));
    } catch { /* Local state can be unavailable in private mode. */ }
  }

  function showToast(msg) {
    const el = document.getElementById("toast");
    const txt = document.getElementById("toastText");
    txt.textContent = msg;
    el.classList.remove("opacity-0");
    el.classList.add("opacity-100");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.classList.remove("opacity-100");
      el.classList.add("opacity-0");
    }, 2100);
  }

  function copyTextToClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        () => showToast("Copied to clipboard"),
        () => fallbackCopy(text)
      );
    } else {
      fallbackCopy(text);
    }
  }

  function fallbackCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    try {
      document.execCommand("copy");
      showToast("Copied to clipboard");
    } catch (e) {
      showToast("Copy blocked — select text manually");
    }
    document.body.removeChild(ta);
  }

  function smartCleanText(text) {
    const trimmed = text.trim();
    if (/^https?:\/\/\S+$/i.test(trimmed)) return text;
    return text.replace(/https?:\/\/[^\s)]+/gi, (match) => {
      const lower = match.toLowerCase();
      if (KEEP_DOMAINS.some((d) => lower.includes(d))) return match;
      return "";
    }).replace(/\s{2,}/g, " ").trim();
  }

  function expandSnippet(tpl) {
    const now = new Date();
    const dateStr = now.toISOString().slice(0, 10);
    const timeStr = now.toTimeString().slice(0, 5);
    return tpl
      .replace(/\{\{date\}\}/g, dateStr)
      .replace(/\{\{time\}\}/g, timeStr)
      .replace(/\{\{datetime\}\}/g, `${dateStr} ${timeStr}`);
  }

  function relativeTime(ts) {
    const diff = Math.max(0, Math.floor(Date.now() / 1000 - Number(ts || 0)));
    if (diff < 60) return "just now";
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function detectMobileDevice() {
    const ua = navigator.userAgent || "";
    if (/iPad/i.test(ua)) {
      document.getElementById("ipadBanner").classList.remove("hidden");
      return "iPhone";
    }
    if (/SmartTV|Tizen|Web0S|AppleTV|GoogleTV|BRAVIA|AFT/i.test(ua)) {
      state.tvMode = true;
      return "TV";
    }
    if (/iPhone/i.test(ua)) return "iPhone";
    if (/Android/i.test(ua)) return "Android";
    return "Windows 11";
  }

  function updateFormFactorUI() {
    const w = window.innerWidth;
    const isTv = !!state.tvMode || w >= 1536;
    document.body.classList.toggle("tv-mode", isTv);
    const tvBtn = document.getElementById("tvModeBtn");
    tvBtn.classList.toggle("pill-active", !!state.tvMode);

    const badge = document.getElementById("formFactorBadge");
    if (badge) {
      if (state.tvMode || w >= 1536) badge.textContent = "TV / 10-ft Layout";
      else if (w >= 1280) badge.textContent = "Desktop Layout";
      else if (w >= 768) badge.textContent = "Laptop Layout";
      else badge.textContent = "Phone Layout";
    }
  }

  function renderBoards() {
    const wrap = document.getElementById("boardPills");
    wrap.innerHTML = BOARDS.map((b) => {
      const active = state.activeBoard === b ? "pill-active" : "bg-[#2C1D40] text-[#E3C8FA] border-[#493366]";
      return `<button type="button" data-board="${escapeHtml(b)}" class="board-pill shrink-0 px-3 py-1 rounded-full text-xs font-semibold border transition ${active}">${escapeHtml(b)}</button>`;
    }).join("");
    wrap.querySelectorAll(".board-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeBoard = btn.dataset.board;
        saveState();
        renderBoards();
        renderClips();
      });
    });
  }

  function renderClips() {
    const q = (document.getElementById("searchInput").value || "").trim().toLowerCase();
    const list = document.getElementById("clipsList");
    const filtered = (state.pinned_clips || []).filter((c) => {
      if (state.activeBoard !== "All" && (c.board || "General") !== state.activeBoard) return false;
      if (state.activeDevice !== "all" && (c.source_app || "") !== state.activeDevice) return false;
      if (q) {
        const hay = `${c.content_text || ""} ${c.board || ""} ${c.source_app || ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    document.getElementById("clipCountLbl").textContent = `${filtered.length} clip${filtered.length === 1 ? "" : "s"}`;

    if (filtered.length === 0) {
      list.innerHTML = `<div class="col-span-full glass-card rounded-2xl p-6 text-center text-xs text-[#AD8BD6]">No clips match this filter yet. Tap <strong>Send</strong> or <strong>Sync</strong> to add clips.</div>`;
      return;
    }

    list.innerHTML = filtered.map((c) => {
      const id = escapeHtml(c.content_hash);
      const text = escapeHtml(c.content_text || c.preview || "");
      const board = escapeHtml(c.board || "General");
      const device = escapeHtml(c.source_app || "Synced");
      const age = relativeTime(c.created_at);
      return `
        <article class="glass-card rounded-2xl p-3.5 flex flex-col justify-between space-y-2.5">
          <div class="space-y-2">
            <div class="flex items-center justify-between gap-2 text-[11px]">
              <div class="flex items-center gap-1.5 min-w-0">
                <span class="px-2 py-0.5 rounded-full bg-[#493366] text-[#F8C870] font-semibold truncate">${board}</span>
                <span class="px-2 py-0.5 rounded-full bg-[#1A1028] text-[#AD8BD6] border border-[#493366]/70 truncate">${device}</span>
              </div>
              <span class="text-[#AD8BD6]/80 shrink-0">${age}</span>
            </div>
            <p class="text-sm tv-text-body text-[#E3C8FA] whitespace-pre-wrap break-words leading-snug max-h-32 overflow-hidden">${text}</p>
          </div>
          <div class="flex items-center justify-between pt-2 border-t border-[#493366]/40">
            <button type="button" data-copy-clip="${id}" class="card-focusable gold-btn tv-btn px-3 py-1.5 rounded-lg text-xs flex items-center gap-1.5">
              <svg aria-hidden="true" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>
              <span>Copy${state.stripLinks ? " Clean" : ""}</span>
            </button>
            <button type="button" data-del-clip="${id}" class="px-2.5 py-1.5 rounded-lg text-xs text-[#AD8BD6] hover:text-rose-300 hover:bg-[#3A2754]/60">
              Remove
            </button>
          </div>
        </article>
      `;
    }).join("");

    list.querySelectorAll("[data-copy-clip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = state.pinned_clips.find((x) => x.content_hash === btn.dataset.copyClip);
        if (!item) return;
        const out = state.stripLinks ? smartCleanText(item.content_text || "") : (item.content_text || "");
        copyTextToClipboard(out);
      });
    });

    list.querySelectorAll("[data-del-clip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.pinned_clips = state.pinned_clips.filter((x) => x.content_hash !== btn.dataset.delClip);
        saveState();
        renderClips();
        showToast("Clip removed locally");
      });
    });

    
  }

  function renderSnippets() {
    const q = (document.getElementById("searchInput").value || "").trim().toLowerCase();
    const list = document.getElementById("snippetsList");
    const filtered = (state.snippets || []).filter((s) => {
      if (!q) return true;
      return `${s.title} ${s.category} ${s.keyword} ${s.content}`.toLowerCase().includes(q);
    });

    if (filtered.length === 0) {
      list.innerHTML = `<div class="col-span-full glass-card rounded-2xl p-6 text-center text-xs text-[#AD8BD6]">No snippets found. Tap <strong>New Snippet</strong> to create one.</div>`;
      return;
    }

    list.innerHTML = filtered.map((s, idx) => {
      const key = escapeHtml(s.id || `s_${state.snippets.indexOf(s)}`);
      return `
        <article class="glass-card rounded-2xl p-3.5 flex flex-col justify-between space-y-2.5">
          <div class="flex items-center justify-between gap-2">
            <div class="min-w-0">
              <h3 class="text-sm md:text-base font-bold text-white truncate">${escapeHtml(s.title)}</h3>
              <div class="flex items-center gap-1.5 mt-0.5 text-[11px] text-[#AD8BD6]">
                <span class="px-2 py-0.5 rounded-full bg-[#493366] text-[#E3C8FA]">${escapeHtml(s.category || "General")}</span>
                ${s.keyword ? `<code class="text-[#F8C870]">${escapeHtml(s.keyword)}</code>` : ""}
              </div>
            </div>
            <button type="button" data-copy-snip="${key}" class="card-focusable gold-btn tv-btn px-3 py-1.5 rounded-lg text-xs shrink-0">Copy</button>
          </div>
          <pre class="text-xs tv-text-body text-[#E3C8FA]/90 bg-[#1A1028] rounded-xl p-2.5 whitespace-pre-wrap break-words font-mono">${escapeHtml(s.content)}</pre>
        </article>
      `;
    }).join("");

    list.querySelectorAll("[data-copy-snip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = state.snippets.find((x, i) => (x.id || `s_${i}`) === btn.dataset.copySnip);
        if (!item) return;
        copyTextToClipboard(expandSnippet(item.content || ""));
      });
    });
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    ["shelf", "snippets", "send", "sync"].forEach((t) => {
      document.getElementById(`view-${t}`).classList.toggle("hidden", t !== tabName);
    });
    document.getElementById("searchWrap").classList.toggle("hidden", tabName === "send" || tabName === "sync");

    document.querySelectorAll(".nav-btn").forEach((b) => {
      const isAct = b.dataset.tab === tabName;
      b.classList.toggle("text-[#F8C870]", isAct);
      b.classList.toggle("text-[#AD8BD6]", !isAct);
    });

    document.querySelectorAll(".side-nav-btn").forEach((b) => {
      const isAct = b.dataset.tab === tabName;
      b.classList.toggle("text-[#F8C870]", isAct);
      b.classList.toggle("bg-[#2C1D40]", isAct);
      b.classList.toggle("border-[#7854A3]/60", isAct);
      b.classList.toggle("text-[#AD8BD6]", !isAct);
      b.classList.toggle("border-transparent", !isAct);
    });

    if (tabName === "shelf") renderClips();
    if (tabName === "snippets") renderSnippets();
  }

  function updateStripButtonUI() {
    const btn = document.getElementById("stripToggleBtn");
    btn.classList.toggle("pill-active", !!state.stripLinks);
  }

  function getSyncHeaders() {
    const h = { "Content-Type": "application/json" };
    if (syncCfg.authMode === "bearer" && syncCfg.apiKey) {
      h["Authorization"] = `Bearer ${syncCfg.apiKey}`;
    } else if (syncCfg.authMode === "x-api-key" && syncCfg.apiKey) {
      h["x-api-key"] = syncCfg.apiKey;
    }
    return h;
  }

  function readSyncInputs() {
    syncCfg.url = document.getElementById("b44Url").value.trim();
    syncCfg.authMode = document.getElementById("b44AuthMode").value;
    syncCfg.apiKey = document.getElementById("b44Key").value.trim();
    saveSyncConfig();
    const badge = document.getElementById("syncBadge");
    badge.textContent = syncCfg.url && syncCfg.apiKey ? "Base44 configured · Ready to sync" : "Local mode · Tap Sync to connect Base44";
  }

  function mergeRemotePayload(remote) {
    if (!remote || typeof remote !== "object") return { clips: 0, snips: 0 };
    let addedClips = 0;
    let addedSnips = 0;

    const clipKey = c => JSON.stringify([c.content_text || "", c.content_html || ""]);
    const existingHashes = new Set(state.pinned_clips.map(clipKey));
    for (const c of remote.pinned_clips || []) {
      if (!c || !c.content_text) continue;
      const h = c.content_hash || `r_${c.content_text.slice(0, 32)}_${c.created_at || 0}`;
      if (!existingHashes.has(clipKey(c))) {
        state.pinned_clips.unshift({ ...c, content_hash: h });
        existingHashes.add(clipKey(c));
        addedClips++;
      }
    }
    state.pinned_clips.sort((a, b) => Number(b.created_at || 0) - Number(a.created_at || 0));

    const existingSnips = new Map(state.snippets.map(s => [JSON.stringify([s.title, s.category || "General"]), s]));
    for (const s of remote.snippets || []) {
      if (!s || !s.title || !s.content) continue;
      const k = JSON.stringify([s.title, s.category || "General"]);
      if (!existingSnips.has(k)) {
        state.snippets.unshift({ ...s, id: s.id || `snip_${Date.now()}_${addedSnips}` });
        existingSnips.set(k, state.snippets[0]);
        addedSnips++;
      } else if (Number(s.updated_at) > Number(existingSnips.get(k).updated_at || 0)) {
        Object.assign(existingSnips.get(k), s);
      }
    }

    if (remote.link_rules) state.link_rules = { ...state.link_rules, ...remote.link_rules };
    saveState();
    renderClips();
    renderSnippets();
    return { clips: addedClips, snips: addedSnips };
  }

  async function pullFromBase44() {
    readSyncInputs();
    const log = document.getElementById("syncLog");
    if (!syncCfg.apiKey || !syncCfg.url.startsWith("https://")) {
      log.textContent = "Enter your HTTPS sync endpoint and key.";
      showToast("Add your Base44 URL and key in Sync");
      return;
    }
    log.textContent = "Pulling from Base44...";
    try {
      const res = await fetch(syncCfg.url, { redirect: "error", cache: "no-store", method: "GET", headers: getSyncHeaders() });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const payload = data.payload || data;
      const added = mergeRemotePayload(payload);
      log.textContent = `Merged from Base44: +${added.clips} clips, +${added.snips} snippets.`;
      document.getElementById("syncBadge").textContent = `Synced ${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
      showToast("Synced from Base44");
    } catch (err) {
      log.textContent = `Sync failed: ${err.message}. Check URL, key, or deploy status.`;
      showToast("Base44 pull failed");
    }
  }

  async function pushToBase44(overrideBody) {
    readSyncInputs();
    const log = document.getElementById("syncLog");
    if (!syncCfg.apiKey || !syncCfg.url.startsWith("https://")) {
      log.textContent = "Saved locally. Add your URL and key in Sync to push to cloud.";
      return false;
    }
    log.textContent = "Pushing to Base44...";
    try {
      const payload = overrideBody || {
        app: "VioletClip",
        schema_version: 1,
        exported_at: Date.now() / 1000,
        link_rules: state.link_rules,
        snippets: state.snippets,
        pinned_clips: state.pinned_clips
      };
      const res = await fetch(syncCfg.url, { redirect: "error", cache: "no-store",
        method: "POST",
        headers: getSyncHeaders(),
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      log.textContent = `Pushed ${state.pinned_clips.length} clips & ${state.snippets.length} snippets to Base44.`;
      document.getElementById("syncBadge").textContent = `Synced ${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
      return true;
    } catch (err) {
      log.textContent = `Push failed: ${err.message}. Kept safely in local storage.`;
      return false;
    }
  }

  // Event Wiring
  document.querySelectorAll(".nav-btn, .side-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.getElementById("tvModeBtn").addEventListener("click", () => {
    state.tvMode = !state.tvMode;
    saveState();
    updateFormFactorUI();
    showToast(state.tvMode ? "TV 10-ft Mode ON" : "Auto Form Factor");
  });

  document.getElementById("searchInput").addEventListener("input", () => {
    if (state.activeTab === "shelf") renderClips();
    if (state.activeTab === "snippets") renderSnippets();
  });

  document.getElementById("deviceFilter").addEventListener("change", (e) => {
    state.activeDevice = e.target.value;
    renderClips();
  });

  document.getElementById("stripToggleBtn").addEventListener("click", () => {
    state.stripLinks = !state.stripLinks;
    saveState();
    updateStripButtonUI();
    renderClips();
    showToast(state.stripLinks ? "Smart Link Stripper ON" : "Smart Link Stripper OFF");
  });

  document.getElementById("quickSyncBtn").addEventListener("click", () => {
    if (!syncCfg.url || !syncCfg.apiKey) {
      switchTab("sync");
      showToast("Enter your Base44 URL and key to sync");
    } else {
      pullFromBase44();
    }
  });

  document.getElementById("pasteFromPhoneBtn").addEventListener("click", async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.readText) {
        const t = await navigator.clipboard.readText();
        if (t) {
          document.getElementById("quickText").value = t;
          showToast("Pasted from clipboard");
          return;
        }
      }
      showToast("Tap inside the box and paste");
    } catch (e) {
      showToast("Tap inside the box and paste");
    }
  });

  document.getElementById("sendQuickBtn").addEventListener("click", async () => {
    const box = document.getElementById("quickText");
    let text = box.value.trim();
    if (!text) {
      showToast("Enter or paste some text first");
      return;
    }
    if (document.getElementById("quickStripChk").checked) {
      text = smartCleanText(text);
    }
    const board = document.getElementById("quickBoard").value;
    const device = document.getElementById("quickDevice").value;
    const newClip = {
      content_hash: `mob_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
      item_type: /^https?:\/\/\S+$/i.test(text) ? "url" : "text",
      content_text: text,
      content_html: "",
      preview: text.slice(0, 180),
      source_app: device,
      board,
      pinned: 1,
      created_at: Date.now() / 1000
    };
    state.pinned_clips.unshift(newClip);
    saveState();
    box.value = "";

    const pushed = await pushToBase44({ pinned_clips: [newClip] });
    switchTab("shelf");
    showToast(pushed ? "Saved & pushed to Base44" : "Saved to local Shelf");
  });

  document.getElementById("pullCloudBtn").addEventListener("click", pullFromBase44);
  document.getElementById("pushCloudBtn").addEventListener("click", async () => {
    const ok = await pushToBase44();
    if (ok) showToast("Pushed snapshot to Base44");
    else showToast("Push failed — check Sync tab");
  });

  document.getElementById("exportJsonBtn").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify({
      app: "VioletClip",
      schema_version: 1,
      exported_at: Date.now() / 1000,
      link_rules: state.link_rules,
      snippets: state.snippets,
      pinned_clips: state.pinned_clips
    }, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "violetclip-sync.json";
    a.click();
    URL.revokeObjectURL(a.href);
    showToast("Downloaded violetclip-sync.json");
  });

  document.getElementById("importJsonInput").addEventListener("change", (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || "{}"));
        const added = mergeRemotePayload(parsed.payload || parsed);
        showToast(`Imported +${added.clips} clips, +${added.snips} snippets`);
      } catch (err) {
        showToast("Invalid JSON file");
      }
    };
    reader.readAsText(file);
    e.target.value = "";
  });

  // Snippet Modal Wiring
  const modal = document.getElementById("snippetModal");
  document.getElementById("openNewSnippetBtn").addEventListener("click", () => modal.classList.remove("hidden"));
  document.getElementById("closeSnippetModalBtn").addEventListener("click", () => modal.classList.add("hidden"));
  document.getElementById("cancelSnippetBtn").addEventListener("click", () => modal.classList.add("hidden"));
  document.getElementById("saveSnippetBtn").addEventListener("click", () => {
    const title = document.getElementById("snipTitle").value.trim();
    const category = document.getElementById("snipCategory").value.trim() || "General";
    const keyword = document.getElementById("snipKeyword").value.trim();
    const content = document.getElementById("snipContent").value.trim();
    if (!title || !content) {
      showToast("Title and content required");
      return;
    }
    state.snippets.unshift({ id: `snip_${Date.now()}`, title, category, keyword, content, updated_at: Date.now() / 1000 });
    saveState();
    document.getElementById("snipTitle").value = "";
    document.getElementById("snipKeyword").value = "";
    document.getElementById("snipContent").value = "";
    modal.classList.add("hidden");
    renderSnippets();
    showToast("Snippet saved");
  });

  document.getElementById("dismissIpadBtn").addEventListener("click", () => {
    document.getElementById("ipadBanner").classList.add("hidden");
  });

  // Keyboard & TV Remote D-Pad Navigation
  function onKey(e) {
    const tag = (document.activeElement && document.activeElement.tagName || "").toLowerCase();
    const inField = tag === "input" || tag === "textarea" || tag === "select";

    if (e.key === "Escape") {
      modal.classList.add("hidden");
      if (inField) document.activeElement.blur();
      return;
    }

    if (!inField) {
      if (e.key === "/") {
        e.preventDefault();
        const s = document.getElementById("searchInput");
        if (state.activeTab === "send" || state.activeTab === "sync") switchTab("shelf");
        s.focus();
        return;
      }
      if (e.key === "1") { switchTab("shelf"); return; }
      if (e.key === "2") { switchTab("snippets"); return; }
      if (e.key === "3") { switchTab("send"); return; }
      if (e.key === "4") { switchTab("sync"); return; }

      if (["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"].includes(e.key)) {
        const cards = Array.from(document.querySelectorAll(`#view-${state.activeTab} .card-focusable`));
        if (cards.length > 0) {
          e.preventDefault();
          const idx = cards.indexOf(document.activeElement);
          const delta = (e.key === "ArrowRight" || e.key === "ArrowDown") ? 1 : -1;
          const next = idx === -1 ? 0 : (idx + delta + cards.length) % cards.length;
          cards[next].focus();
        }
      }
    }
  }
  document.addEventListener("keydown", onKey);
  window.addEventListener("resize", updateFormFactorUI);

  // Init
  const detected = detectMobileDevice();
  document.getElementById("quickDevice").value = detected;
  document.getElementById("b44Url").value = syncCfg.url || "";
  document.getElementById("b44AuthMode").value = syncCfg.authMode || "x-api-key";
  document.getElementById("b44Key").value = syncCfg.apiKey || "";
  if (syncCfg.url) {
    document.getElementById("syncBadge").textContent = "Enter your key under Sync to reconnect";
  }
  switchTab("shelf");
  updateFormFactorUI();
  updateStripButtonUI();
  renderBoards();
  renderClips();
  renderSnippets();


  const backupHelp = document.getElementById('backupHelp');
  const status = document.getElementById('backupStatus');
  const saveButton = document.getElementById('saveShelf');
  const loadButton = document.getElementById('loadShelf');
  if (owner === 'local') {
    backupHelp.textContent = 'Local mode. Sign in for an account shelf. Export any local clips as JSON first to bring them with you.';
    saveButton.textContent = 'Sign in';
    loadButton.hidden = true;
    saveButton.onclick = () => actions.current.login();
  } else {
    backupHelp.textContent = 'Back up clips and snippets to your account. Each backup replaces your previous one. Merge brings saved items to this browser.';
    const perform = async saving => {
      if (saving && !state.pinned_clips.length && !state.snippets.length) {
        status.textContent = 'Your shelf is empty. Add a clip or snippet first.';
        return;
      }
      saveButton.disabled = loadButton.disabled = true;
      status.textContent = saving ? 'Saving…' : 'Loading…';
      try {
        if (saving) {
          await actions.current.save({data:{pinned_clips:state.pinned_clips,snippets:state.snippets}});
          status.textContent = 'Backup saved to your Base44 account.';
        } else {
          const data = await actions.current.load();
          if (!root.contains(status)) return;
          if (data) {
            const added = mergeRemotePayload(data);
            status.textContent = 'Added '+added.clips+' clips and '+added.snips+' snippets.';
          } else status.textContent = 'No backup yet.';
        }
      } catch {
        status.textContent = 'Could not complete backup. Check your sign-in and shelf size or use JSON transfer.';
      } finally {
        saveButton.disabled = loadButton.disabled = false;
      }
    };
    saveButton.onclick = () => perform(true);
    loadButton.onclick = () => perform(false);
  }
  return () => {
    clearTimeout(toastTimer);
    window.removeEventListener('resize',updateFormFactorUI);
    document.removeEventListener('keydown',onKey);
    document.body.classList.remove('tv-mode');
    root.replaceChildren();
  };
}
