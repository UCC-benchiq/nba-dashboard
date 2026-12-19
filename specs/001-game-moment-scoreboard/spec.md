# Feature Specification: Game Moment Scoreboard (POC)

**Feature Branch**: `001-game-moment-scoreboard` (spec directory; no branch was created)

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "POC: a coach opens the dashboard, picks an NBA game from a dropdown
labelled "AWAY @ HOME, date", picks a moment in that game from a second dropdown labelled like
"Q3 08:42", and sees a large scoreboard with both teams' scores at that moment. Data covers about
5 sample games. Nothing else in the UI."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See the score at a chosen moment of a game (Priority: P1)

A coach opens the dashboard, chooses one of the sample games from a game selector, chooses a
moment in that game from a moment selector, and sees a large scoreboard showing both teams'
scores as they stood at that moment.

**Why this priority**: This is the entire proof of concept. It shows that game data flows end to
end from source data to a readable view for a specific point in a game, which every later bench
decision feature depends on.

**Independent Test**: Open the dashboard, choose any sample game and any moment, and check the
scoreboard against that game's source data for that moment.

**Acceptance Scenarios**:

1. **Given** the dashboard is open, **When** the coach opens the game selector, **Then** it lists
   every sample game, each labelled `AWAY @ HOME, date` (for example `BOS @ LAL, 2025-01-15`),
   ordered by date from oldest to newest.
2. **Given** a game is selected, **When** the coach opens the moment selector, **Then** it lists
   that game's moments in game order, each labelled with period and game clock (for example
   `Q3 08:42`).
3. **Given** a game and a moment are selected, **When** the scoreboard is shown, **Then** it
   displays the away team and its score on the left and the home team and its score on the right,
   matching the source data for that moment.
4. **Given** the dashboard has just opened, **When** it finishes loading, **Then** the earliest
   game is selected, its first moment is selected, and the scoreboard shows `0` to `0`.

---

### User Story 2 - Move between moments and games (Priority: P2)

While reviewing a game, the coach picks different moments to see how the score changed, and
switches to a different game to review it the same way.

**Why this priority**: Reviewing a game means looking at more than one moment; switching must
behave predictably so the scoreboard never shows a score from the wrong game.

**Independent Test**: Select a game, step through several moments, then switch games, checking
the scoreboard and the moment selector after each change.

**Acceptance Scenarios**:

1. **Given** a game and moment are selected, **When** the coach picks a different moment,
   **Then** the scoreboard updates to that moment's scores.
2. **Given** a game and moment are selected, **When** the coach picks a different game, **Then**
   the moment selector is replaced with the new game's moments, the first moment of the new game
   is selected, and the scoreboard shows that game's teams at `0` to `0`.

---

### Edge Cases

- **Overtime**: Moments in overtime periods are labelled `OT1`, `OT2`, and so on (for example
  `OT1 03:12`) and appear after the fourth quarter in game order.
- **Several scoring events at the same clock time** (for example a basket followed by free
  throws with no time elapsed): the moment selector shows that clock time once, and the scoreboard
  shows the score after all events at that time.
- **Period boundaries**: The start and end of each period are listed as moments (for example
  `Q2 12:00` and `Q2 00:00`) so the coach can see the score at each break.
- **Data unavailable**: If the game data cannot be loaded, the dashboard shows a short
  plain-language message saying the data could not be loaded, instead of an empty or broken view.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard MUST provide a game selector listing every sample game, labelled
  `AWAY @ HOME, date` with team abbreviations and the date in `YYYY-MM-DD` format, ordered by date
  ascending.
- **FR-002**: The dashboard MUST provide a moment selector listing the moments of the selected
  game in game order, labelled `<period> <clock>` where period is `Q1` to `Q4` or `OT1`, `OT2`,
  ..., and clock is minutes and seconds remaining as `MM:SS`.
- **FR-003**: The moments of a game MUST be the start of each period, every point in the game at
  which the score changes, and the end of each period. Each distinct period and clock time MUST
  appear only once.
- **FR-004**: The dashboard MUST display a scoreboard showing the away team abbreviation and score
  on the left and the home team abbreviation and score on the right, for the selected game and
  moment.
- **FR-005**: The scoreboard scores MUST equal the cumulative score of each team at the selected
  moment according to the game's source data.
- **FR-006**: The scoreboard MUST be the dominant element on the page, with scores displayed large
  enough to read at a distance (see SC-002).
- **FR-007**: Changing the selected game MUST reset the moment selection to the first moment of
  the newly selected game.
- **FR-008**: On first load, the dashboard MUST select the earliest game and its first moment.
- **FR-009**: The dataset MUST contain 5 sample games, each with complete scoring data from the
  start of the game to the final buzzer.
- **FR-010**: The dashboard MUST NOT show any elements other than the game selector, the moment
  selector, the scoreboard, and (only when data fails to load) the error message.

### Key Entities

- **Game**: One sample NBA game. Has an away team, a home team, a date, and an ordered list of
  moments.
- **Team**: A participant in a game, identified by its standard abbreviation (for example `BOS`).
- **Moment**: A point in a game, identified by period and game clock. Has the away team's score
  and the home team's score at that point.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time user can go from opening the dashboard to viewing the score at a
  specific requested moment (for example "Q3 08:42 of the second game") in under 15 seconds.
- **SC-002**: Both scores on the scoreboard can be read correctly from 3 metres away on a standard
  laptop screen.
- **SC-003**: For all 5 sample games, 100% of moments show scores that match the source data.
- **SC-004**: After any selection change, the scoreboard shows the new scores in under 1 second.
- **SC-005**: In a walkthrough, a reviewer finds no UI elements beyond the two selectors and the
  scoreboard.

## Assumptions

- **Users**: A single coach or analyst uses the dashboard; there are no accounts, sign-in, or
  per-user settings.
- **Sample data**: The 5 games are sample data produced for the proof of concept. They need to be
  realistic and internally consistent but are not required to reproduce real NBA games, and the
  UI does not label them as sample data (the description asks for nothing else in the UI).
- **Moment granularity**: "Moment" means each score change plus period starts and ends (FR-003),
  rather than every play or fixed time intervals; this keeps the list meaningful for a scoreboard.
- **Labels**: Team abbreviations (rather than full names) are used in the game label and on the
  scoreboard; dates use `YYYY-MM-DD`.
- **Layout**: Away on the left and home on the right, matching the `AWAY @ HOME` convention.
- **Out of scope**: Player data, play descriptions, charts, recommendations, live data, game
  clock animation, search or filtering of games, and any bench decision logic.
