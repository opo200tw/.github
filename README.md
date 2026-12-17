# opo200tw/.github

這個 repo 產生 [opo200tw 組織首頁](https://github.com/opo200tw)。首頁內容在 [profile/README.md](profile/README.md)，由 [generate_readme.py](generate_readme.py) 產生，不要手動修改。

## 更新方式

- [sync-profile.yml](.github/workflows/sync-profile.yml) 每天 UTC 00:00（台灣時間 08:00）抓取組織 repo 清單並重新產生首頁，有差異才 commit；也可在 Actions 頁面手動執行 Run workflow。
- 專案說明預設取自各 repo 的 About。仍用上游英文 About 的 Fork，說明寫在 generate_readme.py 的覆寫表；改好該 repo 的 About 後，把它從覆寫表刪除。
- 分類與角色依 repo 名稱關鍵字判斷，規則在 generate_readme.py；對不上任何規則的 repo 會列在「其他專案」，看到時補規則。
- 歸檔的 repo 自動移到「已歸檔專案」，說明取自 About。
- 讀取私有 repo 需要 ORG_TOKEN secret。抓不到任何私有 repo 時腳本會中止，不覆蓋現有首頁。
