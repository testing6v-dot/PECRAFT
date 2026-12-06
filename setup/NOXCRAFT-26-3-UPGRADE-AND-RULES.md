# NOXcraft 26.3 upgrade and mandatory rules plan

## Target platform
- Minecraft Java Edition 26.3
- Paper build for 26.3
- Java 25 or newer
- Keep the existing NOXcraft identity and previously planned worlds/features: Hub, SMP, Parkour, BuildBattle, RTP, Lifesteal, homes, economy, NPC navigation, ranks, crates, claims, moderation, logs and Discord integration where compatible.

## Important compatibility gate
The previous core and plugin catalogue were built around Paper 1.21.1 / Java 21. Do not copy those JARs into a 26.3 server and assume they work. Rebuild the custom NOXcraftCore against the 26.3 Paper API and Java 25, then verify every third-party plugin against 26.3. Back up the entire server and world folders before any version migration. A world upgraded to a newer Minecraft version may not be safely downgraded.

## Mandatory rules acceptance
On a player's first join, show a full-screen rules inventory/menu and prevent normal play until the player accepts. Provide:
- "أوافق على القوانين" — records acceptance for that player and allows them to continue.
- "مش موافق" — disconnects the player with a polite message explaining that acceptance is required to play.
- On later joins, skip the menu only if the player has already accepted the current rules version.
- If the rules change, increment RULES_VERSION so every player must review and accept the updated rules.
- Do not let players bypass the gate by moving, chatting, using commands, interacting, or changing worlds before acceptance.
- Store acceptance persistently by UUID for authenticated accounts; for offline/cracked mode, do not treat a username alone as a secure identity. Resolve the authentication design before public launch, especially with Geyser/Floodgate.
- Keep a visible /rules command so players can review the rules later.
- Staff must not be able to silently accept on behalf of players; any staff bypass must be explicit, permission-limited, and logged.

## Suggested first rules text
1. احترم كل اللاعبين وممنوع الإهانة أو التنمر أو المضايقات.
2. ممنوع السبام أو إزعاج الشات أو الإعلانات العشوائية.
3. ممنوع الغش أو استغلال الثغرات أو استخدام برامج تمنح أفضلية غير عادلة.
4. ممنوع تخريب ممتلكات اللاعبين أو سرقة أغراضهم خارج الأنظمة المسموح بها.
5. التزم بتعليمات الإدارة، ويحق لك الاعتراض بأدب عبر وسيلة الشكاوى.
6. ممنوع انتحال شخصية لاعب أو إداري.
7. ممنوع نشر روابط ضارة أو طلب بيانات الدخول أو مشاركة كلمات المرور.
8. استخدم القنوات والعوالم المخصصة لكل نشاط.
9. العقوبات تكون حسب المخالفة، ويمكن تقديم استئناف للإدارة.
10. دخولك للسيرفر يعني موافقتك على الالتزام بهذه القواعد بعد الضغط على زر الموافقة.

## Client version compatibility
Use ViaVersion and ViaBackwards only for the exact client versions their current releases support. They do not guarantee every old and future version. Bedrock access is a separate Geyser/Floodgate path and requires a reachable UDP allocation from the host. Verify Java and Bedrock joins independently.

## 100 additional plugin candidates
Do not install 100 plugins at once. First create a reviewed candidate catalogue, then select only compatible, non-overlapping plugins. Group candidates by purpose:
- Lobby and navigation
- Minigames and events
- SMP progression and quests
- Economy, auctions and player shops
- Cosmetics and social features
- Moderation, logging and recovery
- Performance and diagnostics
- Cross-play and compatibility

Every candidate must have: official download source, supported Minecraft version, required dependencies, memory/performance cost, configuration checklist, overlap/conflict review, and a test result. Avoid duplicate systems (multiple economy providers, claim managers, punishment managers, menus or NPC plugins). The project is Paper plugin-based; Forge/Fabric mods cannot simply be dropped into its plugins folder.

## Deployment checklist
1. Stop the server and download a full backup.
2. Confirm Falix offers Java 25 and Paper 26.3.
3. Build NOXcraftCore for Paper 26.3 / Java 25.
4. Install a small compatible batch, restart, inspect console and /plugins.
5. Test rules gate, worlds, permissions, economy, protection, parkour, build battle, RTP, Lifesteal, Java clients and Bedrock clients.
6. Add optional plugins in small batches and measure spark timings before expanding.
7. Do not announce 26.3 or mandatory rules as live until tests pass.
