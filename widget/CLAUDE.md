# widget/

React (Vite) chat widget, built as **one JS bundle** that can be embedded on any website. Root rules in `../CLAUDE.md` still apply.

## Commands (run in this folder)
- `npm run dev`: dev server (default http://localhost:5173)
- `npm run build`: production bundle

## Rules
- No API keys in the frontend; it only talks to the backend.
- Backend streams answers over SSE; render tokens as they arrive.
- Each answer shows its source link (`youtu.be/ID?t=seconds`) and thumbs up/down.
- Keep the bundle small and its CSS scoped so it does not clash with the host site.

## Current state
Unmodified Vite React template scaffold. No chat UI yet.
