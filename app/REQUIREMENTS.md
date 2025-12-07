## Design

Here is the UI/UX concept for your local AI search engine:

---

**Core Experience Philosophy**

This is not a chatbot. It is a search engine that happens to use an LLM to synthesize answers. The user types a query, presses Enter, and receives a structured response: an AI-generated summary at the top, followed by a traditional list of web results. There is no conversation history, no "Ask a follow-up" prompt, and no typing indicators. Each query is a self-contained transaction. The goal is to answer the question immediately and transparently, then get out of the way.

---

**Core UI Components**

**1. The Search Bar (Hero Element)**

- Occupies the top 15% of the viewport on load. Centered, with generous whitespace around it.
- Rounded corners, subtle inner shadow. The cursor blinks on load, inviting input.
- As the user types, a dropdown appears with 3-4 suggestions from local search history (no external API calls). These are dimmed and unobtrusive.
- On submission, the search bar shrinks to 40% width and docks to the top of the page, persisting as a fixed header. This maintains context without dominating the screen.

**2. The AI Answer Card**

- Appears first, before any web results. Rendered as a distinct card with a subtle left border accent (4px solid line) in a calm green.
- Background is slightly elevated from the page (5% opacity increase). This signals: "This is the synthesized answer."
- Typography is 18px, line-height 1.6, optimized for readability. The text is left-aligned, ragged right.
- Below the answer text, a row of small, numbered "Source" pills appears (e.g., "[1] Wikipedia", "[2] GitHub"). Each pill is clickable and scrolls the user to the corresponding web result.
- If the AI cannot find a confident answer, the card displays: "I couldn't find a clear answer in the search results. Try rephrasing your query or check the web results below." This avoids hallucination.

**3. Web Results List**

- Appears below a thin horizontal rule (1px, 20% opacity). This separation is important: AI answer first, raw results second.
- Each result is a block: title (20px, blue, bold), URL (14px, gray, truncated), snippet (16px, 2 lines max, ellipsized).
- Hover state: background shifts from transparent to 3% opacity white. The title darkens. No other animation.
- Clicking the title opens the link in a new tab. Clicking anywhere else on the result block does nothing (no accidental navigation).
- Results are numbered, corresponding to the source pills in the AI answer card. This creates a clear mental model: "The AI read these specific results."

**4. Loading States**

- When a query is submitted, the search bar shows a small spinner inside its right edge. The rest of the page fades to 60% opacity.
- The AI answer card appears as a skeleton loader: a gray placeholder block with pulsing animation. Once the AI response is ready, it populates in one frame (no character-by-character streaming for POC).
- Web results appear as a list of skeleton text lines. Once loaded, they populate instantly.

**5. Empty State**

- On first load, the page shows only the hero search bar and a single line of microcopy below it: "Search the web privately. All processing happens on your machine."
- No example queries, no trending searches, no UI noise.

---

**User Journey Narrative**

The user opens the app. They see a blank page with a single search bar. The cursor blinks. They type "open source football analytics datasets" and press Enter.

The search bar shrinks and docks to the top. The page fades. A skeleton card appears where the AI answer will be. After 3-4 seconds, the skeleton is replaced by a concise, three-paragraph summary of the best datasets, with three source pills below it: "[1] Kaggle", "[2] StatsBomb", "[3] GitHub".

Below a thin line, the raw web results appear: 10 blue links with snippets. The user scans the AI answer, then clicks the "[2]" pill. The page scrolls smoothly to result #2, a StatsBomb link. They open it in a new tab.

The user has their answer. The search bar remains docked at the top, ready for the next query. If they type again, the AI answer card and results are instantly replaced—no history, no scrollback, no chat.

---

**UX Principles**

- **Transparency First:** The user always sees what sources the AI used. No hidden reasoning.
- **Speed Over Polish:** Loading is acknowledged but not hidden. The user understands the system is working locally.
- **No Conversation Debt:** Each query is independent. The user never has to scroll up to see previous answers.
- **Familiar Patterns:** The web results look like Google. The AI answer looks like a featured snippet. No learning curve.
- **Respect for Attention:** No animations beyond hover states. No notifications. No "Did you mean?" interruptions.

This is a search engine that uses AI, not an AI that happens to search.

---

## context

Everything you need is in the readme,
by default the app is going to use the stream response, but modular enought to just replace with the other api (non stream)
lets add a global state to store simple configs like stream, max-results, etc. and a place to get them.
please everything simple, components with little logic as possible. Buisness logic centralized by domain.
env variables to have endpoints to use.
loading, success, error states.

## Stack
Bun, Vue, backend SQL store (Postgres by default)

## Dont's

DO not overengineer.
Do not overcomplexity
Do not overkill
