name: Social Media Manager
on:
  schedule:
    - cron: "0 4 * * *"
    - cron: "0 6 * * *"
    - cron: "0 */3 * * *"
    - cron: "30 4 * * 1"
  workflow_dispatch:
    inputs:
      mode:
        description: "post, comments, report ya morning"
        default: "morning"
permissions:
  contents: write
concurrency:
  group: manager
  cancel-in-progress: false
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install groq requests
      - name: Run manager
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          FB_PAGE_ID: ${{ secrets.FB_PAGE_ID }}
          FB_PAGE_TOKEN: ${{ secrets.FB_PAGE_TOKEN }}
          IG_USER_ID: ${{ secrets.IG_USER_ID }}
          EMAIL_ADDRESS: ${{ secrets.EMAIL_ADDRESS }}
          EMAIL_APP_PASSWORD: ${{ secrets.EMAIL_APP_PASSWORD }}
          WHATSAPP_NUMBER: ${{ secrets.WHATSAPP_NUMBER }}
          MAKE_WEBHOOK_URL: ${{ secrets.MAKE_WEBHOOK_URL }}
          REPO: ${{ github.repository }}
        run: |
          case "${{ github.event.schedule }}" in
            "0 4 * * *") MODE=morning ;;
            "0 6 * * *") MODE=post ;;
            "0 */3 * * *") MODE=comments ;;
            "30 4 * * 1") MODE=report ;;
            *) MODE="${{ inputs.mode }}" ;;
          esac
          python manager.py "$MODE"
      - name: Save state
        run: |
          git config user.name "manager-bot"
          git config user.email "bot@users.noreply.github.com"
          git add data/state.json || true
          git diff --cached --quiet || (git commit -m "update state" && git pull --rebase && git push)
