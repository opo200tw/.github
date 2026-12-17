import json
import os
import sys

def main():
    json_path = sys.argv[1] if len(sys.argv) > 1 else "repos.json"
    if not os.path.exists(json_path):
        print(f"Error: {json_path} not found")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        repos = json.load(f)

    if len(repos) < 10:
        print(f"Error: Only {len(repos)} repositories fetched. Aborting.")
        sys.exit(1)

    # 沒有 ORG_TOKEN 時 workflow 會退回 GITHUB_TOKEN，只抓得到公開 repo；
    # 照常產生會把所有私有專案從首頁默默刪掉，所以直接中止。
    if not any(r.get("isPrivate") for r in repos):
        print("Error: No private repositories fetched. ORG_TOKEN missing or expired? Aborting.")
        sys.exit(1)

    animal_speaker_repos = []
    camera_active_repos = []
    camera_sensor_repos = []
    medical_repos = []
    tool_repos = []
    other_repos = []
    archived_repos = []
    fork_stream_repos = []
    fork_media_repos = []
    fork_core_repos = []

    # 相機專用感測器與核心模組庫名單：名稱 -> 適用硬體 / 類型
    sensor_tags = {
        "ESP32_ApplicationShield": "Heimann HTPAd",
        "ESP32_ApplicationShield_HTPA": "Heimann HTPAd",
        "MLX90640-With-STM32": "MLX90640",
        "x-cube-tof1": "VL53L4 TOF",
        "ringbuff": "Lock-Free Buffer",
        "mbedtls": "SSL/TLS 加密",
    }

    # 忽略的展示/內部庫名單
    ignored_repo_names = {".github", "demo-repository"}

    stream_forks = {"RTSPtoWeb", "html5_rtsp_player", "ipchub", "lal", "naza", "jessibuca"}
    media_forks = {"faac", "libg7112aac", "colorbar", "leptonica", "stb"}

    # 外部 Fork 的分類
    fork_categories = {
        "RTSPtoWeb": "音視訊串流",
        "html5_rtsp_player": "音視訊串流",
        "ipchub": "音視訊串流",
        "lal": "音視訊串流",
        "naza": "音視訊串流",
        "jessibuca": "音視訊串流",
        "faac": "音訊轉碼",
        "libg7112aac": "音訊轉碼",
        "colorbar": "影像測試",
        "leptonica": "影像演算法",
        "stb": "單檔工具庫",
        "csv_parser": "底層參考",
        "crc32": "演算法原理",
        "snagboot": "燒錄復原",
        "toolchains-builder": "工具鏈建置",
        "doc": "協定規範",
    }

    # 說明覆寫：只放 repo About 仍是上游英文原文、尚未改成中文說明的 Fork。
    # 某個 repo 的 About 改好後，把它從這裡刪掉，首頁就會改用 About。
    desc_overrides = {
        "ESP32_ApplicationShield": "Heimann HTPAd 熱電堆陣列熱成像感測器驅動與校準計算（ESP32 平台）",
        "MLX90640-With-STM32": "Melexis MLX90640 32×24 像素紅外熱成像陣列感測器驅動（STM32 平台）",
        "ringbuff": "高效無鎖環形緩衝區（作為 UM-GPM7-camera 內部 lib/RingBuffer Lock-Free SPSC 音視訊緩衝之核心基礎）",
        "mbedtls": "輕量級嵌入式 SSL/TLS 加密庫（作為 UM-GPM7-camera 內部 lib/mbedtls 與 lwIP 網路安全連線之核心基礎）",
        "RTSPtoWeb": "RTSP 轉 Web 播放伺服器（支援 WebRTC / MSE / HLS 瀏覽器即時預覽）",
        "html5_rtsp_player": "HTML5 RTSP 網頁播放器前端組件（免外掛瀏覽器播放）",
        "ipchub": "輕量級網路攝影機（IPC）流媒體伺服器與集中管理",
        "lal": "高效能音視訊直播流媒體伺服器（RTMP / RTSP / HLS / HTTP-FLV）",
        "naza": "Go 語言基礎公用函式庫（lal 串流伺服器依賴）",
        "faac": "AAC 音訊壓縮編碼庫（Freeware Advanced Audio Coder）",
        "libg7112aac": "嵌入式音訊轉碼庫（G.711 語音編碼轉 AAC 格式）",
        "colorbar": "彩色測試圖條生成器（生成 RGB/YUV 各解析度測試圖，用於相機 ISP 除錯）",
        "leptonica": "C 語言高效影像分析與幾何轉換演算法庫",
        "stb": "知名 C/C++ Header-only 單檔工具庫（stb_image, stb_truetype 等）",
        "csv_parser": "純 C 語言 CSV 表格解析器（用於讀取感測器校準表與設定檔）",
        "crc32": "高效 CRC32 校驗演算法庫（用於封包驗證與 OTA 完整性校驗）",
        "doc": "音視訊 RFC 標準協議規範與測試用音視訊檔案庫",
    }

    for r in repos:
        name = r.get("name", "")
        desc = desc_overrides.get(name, r.get("description") or "")
        is_archived = r.get("isArchived", False)
        is_fork = r.get("isFork", False)
        is_private = r.get("isPrivate", True)
        url = r.get("url", f"https://github.com/opo200tw/{name}")
        lname = name.lower()

        if name in ignored_repo_names:
            continue

        vis = "私有" if is_private else ("參考" if is_fork else "開源")

        item = {
            "name": name,
            "desc": desc,
            "url": url,
            "vis": vis,
        }

        # 1. 已歸檔專案（獨立專區）
        if is_archived:
            archived_repos.append(item)
            continue

        # 2. 相機感測器與核心模組庫（優先於一般 Fork 判定）
        if name in sensor_tags:
            item["tag"] = sensor_tags[name]
            camera_sensor_repos.append(item)
            continue

        # 3. 外部 Fork 基礎庫 / 開發除錯工具與協定參考鏡像
        if is_fork:
            item["category"] = fork_categories.get(name, "基礎庫")
            if name in stream_forks:
                fork_stream_repos.append(item)
            elif name in media_forks:
                fork_media_repos.append(item)
            else:
                fork_core_repos.append(item)
            continue

        # 4. Animal Speaker / GPM4 系列
        if "animalspeaker" in lname or "gpm4" in lname:
            if "releases" in lname:
                item["role"] = "韌體發行映像"
            elif "animalspeaker" in lname:
                item["role"] = "產品韌體正本（Canonical）"
            elif "doc" in lname:
                item["role"] = "原廠規格與手冊庫"
            elif name == "UM-GPM4":
                item["role"] = "平台對照庫（Platform Umbrella）"
            elif "image-tool" in lname:
                item["role"] = "UI 圖像轉換工具"
            else:
                item["role"] = "SDK 歷史快照"
            animal_speaker_repos.append(item)
            continue

        # 5. 相機與影像系統主專案
        if "camera" in lname or "gpm7" in lname or "thermal" in lname or "blackbody" in lname:
            if name == "UM-GPM7-camera":
                item["role"] = "主要產品正本（Canonical）"
            elif name == "UM-GPM7":
                item["role"] = "平台治理庫（Platform Umbrella）"
            elif "sdk" in lname:
                item["role"] = "平台 SDK 對照庫"
            elif "doc" in lname:
                item["role"] = "原廠規格與硬體設計庫"
            elif "undistort" in lname:
                item["role"] = "鏡頭校準與雙光對齊"
            elif "blackbody" in lname:
                item["role"] = "相機子專案"
            else:
                item["role"] = "主要專案"
            camera_active_repos.append(item)
            continue

        # 6. 自研開發與量產除錯工具（tutk, agents-serial-term, nrf-command-line-factory）
        if "tutk" in lname or "term" in lname or "tool" in lname or "demo" in lname or "factory" in lname or "serial" in lname:
            if "tutk" in lname:
                item["role"] = "P2P 串流 SDK 移植與除錯 CLI"
            elif "term" in lname:
                item["role"] = "跨平台序列除錯終端（Go TUI）"
            elif "factory" in lname:
                item["role"] = "工廠量產自動化燒錄與測試"
            else:
                item["role"] = "開發輔助工具"
            tool_repos.append(item)
            continue

        # 7. 醫療與物聯網韌體（Medical & IoT Systems）
        if "neurotek" in lname or "heartmath" in lname or "emdr" in lname:
            if name == "UM-odi-neurotek-ble-system":
                item["role"] = "系統整合工作區（Umbrella Workspace）"
            elif name == "odi-neurotek-ble-system-fw":
                item["role"] = "醫療設備系統韌體（Zephyr / NCS）"
            elif name == "odi-neurotek-ble-system-sw":
                item["role"] = "跨平台應用軟體（Flutter App）"
            elif "doc" in lname:
                item["role"] = "系統文件"
            elif "heartmath" in lname:
                item["role"] = "HeartMath 產品韌體正本"
            elif "emdr" in lname:
                item["role"] = "EMDR 產品韌體正本"
            else:
                item["role"] = "醫療韌體專案"
            medical_repos.append(item)
            continue

        # 8. 尚未分類：另列一區，不硬塞進既有領域
        other_repos.append(item)

    for group in (animal_speaker_repos, camera_active_repos, camera_sensor_repos, medical_repos,
                  tool_repos, other_repos, archived_repos, fork_stream_repos, fork_media_repos,
                  fork_core_repos):
        group.sort(key=lambda x: x["name"])

    def role_table(group, default_role):
        out = [
            "| 專案 / 儲存庫 | 權限 | 角色與定位 | 說明 |",
            "| :--- | :---: | :--- | :--- |",
        ]
        for r in group:
            out.append(f"| [**{r['name']}**]({r['url']}) | {r['vis']} | **{r.get('role', default_role)}** | {r['desc']} |")
        return out

    def fork_table(group):
        out = [
            "| 工具 / 參考鏡像 | 領域 / 分類 | 說明與用途 |",
            "| :--- | :--- | :--- |",
        ]
        for r in group:
            out.append(f"| [**{r['name']}**]({r['url']}) | **{r['category']}** | {r['desc']} |")
        return out

    # 渲染 Markdown
    lines = [
        "<!-- 本檔由 generate_readme.py 每日自動產生，直接修改會被覆蓋；維護方式見本 repo 的 README.md -->",
        "# opo200tw",
        "",
        "> **專注於嵌入式系統（Embedded Systems）、晶片平台 SDK 治理、雙光熱成像與智慧相機（Thermal & Vision AI）、BLE 醫療物聯網（Medical IoT）及量產除錯工具開發。**",
        "",
        "<p align=\"left\">",
        "  <img src=\"https://img.shields.io/badge/Language-C%20%7C%20C%2B%2B%20%7C%20Go%20%7C%20Python%20%7C%20Dart-green?style=flat-square\" alt=\"Languages\" />",
        "  <img src=\"https://img.shields.io/badge/RTOS-Zephyr%20%7C%20FreeRTOS-purple?style=flat-square\" alt=\"RTOS\" />",
        "  <img src=\"https://img.shields.io/badge/Silicon-Nordic%20nRF%20%7C%20GeneralPlus%20GPM-orange?style=flat-square\" alt=\"Silicon\" />",
        "</p>",
        "",
        "權限欄：「私有」為商業產品程式碼，連結只對組織成員有效；「開源」為自研公開專案；「參考」為外部 Fork。",
        "",
        "---",
        "",
        "## Animal Speaker（雙機式動物呼叫器 / GPM4 系列）",
        "",
        "> **雙機式動物叫聲遊戲呼叫器（Game-Call Device）韌體與晶片平台架構**",
        "",
    ]
    lines += role_table(animal_speaker_repos, "專案")

    lines += [
        "",
        "---",
        "",
        "## 影像、相機與感測系統（Vision, Camera & Sensing / GPM7 系列）",
        "",
        "### 核心專案與平台規格",
        "",
    ]
    lines += role_table(camera_active_repos, "主要專案")

    if camera_sensor_repos:
        lines += [
            "",
            "### 感測器驅動與核心模組（Sensors & Core Modules）",
            "",
            "| 模組 / 儲存庫 | 權限 | 適用硬體 / 類型 | 說明 |",
            "| :--- | :---: | :--- | :--- |",
        ]
        for r in camera_sensor_repos:
            lines.append(f"| [**{r['name']}**]({r['url']}) | {r['vis']} | **{r['tag']}** | {r['desc']} |")

    if medical_repos:
        lines += [
            "",
            "---",
            "",
            "## 醫療照護與 BLE 物聯網韌體（Medical & IoT Systems）",
            "",
        ]
        lines += role_table(medical_repos, "醫療韌體專案")

    if tool_repos:
        lines += [
            "",
            "---",
            "",
            "## 自研開發與量產除錯工具（In-house Tools & Utilities）",
            "",
        ]
        lines += role_table(tool_repos, "開發與輔助工具")

    if other_repos:
        lines += [
            "",
            "---",
            "",
            "## 其他專案（尚未分類）",
            "",
        ]
        lines += role_table(other_repos, "專案")

    lines += [
        "",
        "---",
        "",
        "## 開源技術與協定參考鏡像（Third-party Mirrors & Reference Libraries）",
        "",
        "### 音視訊串流與播放測試",
        "",
    ]
    lines += fork_table(fork_stream_repos)
    lines += [
        "",
        "### 音訊轉碼與影像處理",
        "",
    ]
    lines += fork_table(fork_media_repos)
    lines += [
        "",
        "### 底層演算法、工具鏈與系統輔助",
        "",
    ]
    lines += fork_table(fork_core_repos)

    if archived_repos:
        lines += [
            "",
            "---",
            "",
            "## 已歸檔專案（Archived Projects）",
            "",
            "| 專案 / 儲存庫 | 權限 | 歸檔說明與重構去向 |",
            "| :--- | :---: | :--- |",
        ]
        for r in archived_repos:
            lines.append(f"| [**{r['name']}**]({r['url']}) | {r['vis']} | {r['desc'] or '歷史專案已歸檔封存'} |")

    lines.append("")

    os.makedirs("profile", exist_ok=True)
    with open("profile/README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("Generated profile/README.md successfully.")

if __name__ == "__main__":
    main()
