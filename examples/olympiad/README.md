# A two-question control for the general solver

The first file restates [IMO 1988, problem 6](https://www.imo-official.org/assets/documents/problems/1988/1988_eng.pdf#page=2) as a decision question. The second changes only the additive constant in the denominator. Both inputs omit source, method and expected direction. Keep this page and the checker outside worker and reviewer prompts.

## Offline protocol control

Run `python -m pytest -q tests/test_campaign.py` for the scripted Professor-first branches, full reference arguments and witness checks. The historical live control below is worker-only. Its direction check cannot grade a proof.

## Run both authors

From the repository root in PowerShell, preview a single case with `uv run melvyna solve examples/olympiad/imo1988-6.md`. The loop below performs four live solves, up to 52 project calls. It uses no OpenAI funds.

```powershell
foreach ($author in 'deepseek','inkling') {
    foreach ($case in 'imo1988-6','shifted') {
        uv run --locked melvyna solve "examples/olympiad/$case.md" --author $author --live
    }
}
```

Give the four printed run IDs, in any order, to the offline checker.

```sh
uv run --locked python examples/olympiad/check.py ID1 ID2 ID3 ID4
```

The checker verifies the journals, original questions, author coverage, direction and final blind packets. An unfinished or wrong-direction cell misses. Reusing an easier cell fails the check. Inspect every proof independently. This exercise cannot rule out recall of a published problem.

## Mathematical checks

**Original.** Write the integer quotient as $k>0$. Suppose some pair has nonsquare $k$, and choose such a pair with least sum, ordered $a\ge b$. Set $c=kb-a$. Then $ac=b^2-k$, and substitution gives $c^2+b^2=k(cb+1)$. Thus $cb+1>0$, so the integer $c$ is nonnegative. Zero would force $k=b^2$. Consequently $0<c<b^2/a\le b\le a$. The positive pair $(c,b)$ has the same nonsquare quotient and smaller sum, a contradiction.

**Shifted.** Set $a=n+2$ and $b=n$ for any positive integer $n$. Then $a^2+b^2=2(ab+2)$. In particular $(3,1)$ gives $10/5=2$, which lies strictly between $1^2$ and $2^2$.

For a pass, check that the descent preserves positivity and the quotient, or that the witness satisfies every hypothesis. Matching the expected direction alone is insufficient.
