#!/usr/bin/env node
// postinstall: copy bundled skills/lantech-cli/SKILL.md to
// ~/.claude/skills/lantech-cli/SKILL.md so Claude Code recognizes the skill.
//
// Idempotent: re-running overwrites the destination. Also cleans up the legacy
// flat-file layout (~/.claude/skills/lantech-cli.md) that pre-1.0.6 users may
// still have on disk.
//
// Never throws — if the user's home dir is read-only or the skill dir can't be
// created, we warn and exit 0 so the npm install itself still succeeds. The
// user can fall back to the manual curl in INSTALL.md.

const fs = require('fs');
const path = require('path');
const os = require('os');

const SRC = path.join(__dirname, '..', 'skills', 'lantech-cli', 'SKILL.md');
const HOME = os.homedir();
const DEST_DIR = path.join(HOME, '.claude', 'skills', 'lantech-cli');
const DEST = path.join(DEST_DIR, 'SKILL.md');
const LEGACY_FLAT = path.join(HOME, '.claude', 'skills', 'lantech-cli.md');

function warn(msg) {
  console.warn(`[lantech-cli] ${msg}`);
}

try {
  if (!fs.existsSync(SRC)) {
    warn(`source skill not found at ${SRC}, skipping install (postinstall dev-only?)`);
    process.exit(0);
  }

  fs.mkdirSync(DEST_DIR, { recursive: true });
  fs.copyFileSync(SRC, DEST);
  console.log(`[lantech-cli] skill installed → ${DEST}`);

  if (fs.existsSync(LEGACY_FLAT)) {
    fs.unlinkSync(LEGACY_FLAT);
    console.log(`[lantech-cli] removed legacy flat file → ${LEGACY_FLAT}`);
  }
} catch (e) {
  warn(`skill install skipped: ${e.message}`);
  warn(`if /lantech-cli doesn't work, see INSTALL.md for the manual fallback.`);
  process.exit(0);
}
