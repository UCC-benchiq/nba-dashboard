import { Card } from './components/Card'
import type { Snapshot, Team } from './data'

interface ScoreboardProps {
  away: Team
  home: Team
  snapshot: Snapshot | null
}

interface TeamScoreProps {
  side: 'Away' | 'Home'
  team: Team
  score: number | null
}

function TeamScore({ side, team, score }: TeamScoreProps) {
  return (
    <div className="flex flex-col items-center gap-3 px-4 py-10 sm:py-14">
      <span className="text-base text-muted">{side}</span>
      <span className="font-display text-team font-semibold tracking-wide">
        {team.abbreviation}
      </span>
      <span className="font-display text-score font-bold tabular-nums">
        {score ?? '–'}
      </span>
    </div>
  )
}

export function Scoreboard({ away, home, snapshot }: ScoreboardProps) {
  const summary = snapshot
    ? `${away.abbreviation} ${snapshot.away_score}, ${home.abbreviation} ${snapshot.home_score}`
    : 'Loading score'

  return (
    <Card className="p-0" aria-label="Scoreboard">
      <p className="sr-only" aria-live="polite">
        {summary}
      </p>
      <div className="grid grid-cols-2 divide-x divide-line" aria-hidden="true">
        <TeamScore side="Away" team={away} score={snapshot?.away_score ?? null} />
        <TeamScore side="Home" team={home} score={snapshot?.home_score ?? null} />
      </div>
    </Card>
  )
}
