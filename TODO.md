
# TODO: Consistent CSS + Dark Theme Upgrade

## Approved Plan Steps (in order):

1. ✅ **Created TODO.md** - Track progress here.

2. ✅ **Rewrote static/style.css** 
   - Complete modern CSS with variables, light/dark themes, responsive design, consistent classes.
   - Removed invalid syntax, global selectors.

3. ✅ **Updated app_fixed.py**
   - Added `app.secret_key` for sessions.
   - Added `@app.before_request` for theme session management.
   - Added `/toggle_theme` POST route.
   - Added `theme` param to ALL render_template calls.
4. ✅ **Standardized ALL templates**:
   - Created shared _base.html with header/nav/theme toggle
   - Converted index.html ✅
   - Converted predict_survival.html ✅ (kept game JS)
   - Converted character_stats.html ✅ 
   - Converted leaderboard.html ✅ 
   - Converted add_character.html ✅ 
   - Converted titanic_logs.html ✅ 
   - Converted end_screen.html ✅

4. **Standardize templates** (remove inline styles, ensure CSS link & body class="{{ 'dark' if theme=='dark' else 'light' }}", add theme toggle HTML/JS, convert to CSS classes):
   - templates/index.html
   - templates/predict_survival.html
   - templates/character_stats.html
   - templates/leaderboard.html
   - templates/add_character.html
   - templates/titanic_logs.html
   - templates/end_screen.html

5. **Test & Verify**
   - Run `python app_fixed.py`
   - Visit all pages, toggle theme persists across pages/nav.
   - Check responsive, dark mode visuals, JS functionality.
   - Update TODO.

6. **attempt_completion**

*Next: Standardize templates (starting with index.html)*


5. **Test & Verify**
   - Run `python app_fixed.py`
   - Visit all pages, toggle theme persists across pages/nav.
   - Check responsive, dark mode visuals, JS functionality.
   - Update TODO.

6. **attempt_completion**

*Next: Update app_fixed.py*


