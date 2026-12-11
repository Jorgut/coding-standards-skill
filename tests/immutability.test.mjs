import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const skill = readFileSync(new URL('../SKILL.md', import.meta.url), 'utf8')
const snippet = skill.match(/const sortedMarkets = useMemo\(\(\) => \{\n([\s\S]*?)\n\}, \[markets\]\)/)
assert.ok(snippet, 'Documented sort example must remain discoverable')
// Execute only the checked-in example; this fixture is not for untrusted input.
const sort = new Function('markets', snippet[1])
const oldSort = markets => markets.sort((a, b) => b.volume - a.volume)

function arrays(length) {
  if (length === 0) return [[]]
  return arrays(length - 1).flatMap(prefix => [-1, 0, 1].map(x => [...prefix, x]))
}
function assertProperties(fn, volumes) {
  const input = volumes.map((volume, id) => ({ volume, id }))
  const before = input.map(x => ({ ...x }))
  const output = fn(input)
  assert.deepEqual(input, before, 'input order and values preserved')
  assert.notEqual(output, input, 'output has independent array identity')
  assert.deepEqual(output.map(x => x.id).sort((a,b) => a-b), before.map(x => x.id))
  assert.ok(output.every((x,i) => i === 0 || output[i-1].volume >= x.volume))
  assert.deepEqual(fn(output), output, 'sorting is idempotent')
}

test('historical documentation defect is reproducible', () => {
  assert.throws(() => assertProperties(oldSort, [-1, 1]), /input order/)
})

test('documented fix satisfies properties across 121 finite input arrays', () => {
  let cases = 0
  for (let n = 0; n <= 4; n++) {
    for (const volumes of arrays(n)) {
      assertProperties(sort, volumes)
      cases++
    }
  }
  assert.equal(cases, 121)
})

// Deterministic sampling; failures report the exact input for replay.
test('seeded sorting properties across 1024 generated arrays', () => {
  let state = 624
  function next() {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0
    return state
  }
  const edges = [-Number.MAX_SAFE_INTEGER, -1, 0, 1, Number.MAX_SAFE_INTEGER]
  for (let i = 0; i < 1024; i++) {
    const n = (next() >>> 16) % 129
    const values = Array.from({ length: n }, () => {
      const x = next() >>> 8
      return x % 3 === 0 ? edges[x % edges.length] : (x % 200001) - 100000
    })
    try {
      assertProperties(sort, values)
    } catch (error) {
      throw new Error(`seed=624 case=${i} input=${JSON.stringify(values)}`, { cause: error })
    }
  }
})
