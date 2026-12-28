import test from 'node:test'
import assert from 'node:assert/strict'
import { roleHomePath } from '../src/utils/session.js'

test('routes each supported role to its own dashboard', () => {
  assert.equal(roleHomePath('employee'), '/employee')
  assert.equal(roleHomePath('admin'), '/admin')
  assert.equal(roleHomePath('support_agent'), '/support-agent')
})

test('sends unknown or missing roles to sign in', () => {
  assert.equal(roleHomePath('visitor'), '/login')
  assert.equal(roleHomePath(null), '/login')
})
