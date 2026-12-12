
with open('game/tariff-wars/index.html', encoding='utf-8') as f:
    content = f.read()

# ── 1. Add new keys: C (spit), V (boomerang), R (rage mode) ──────────────────
content = content.replace(
    "      s:     this.input.keyboard.addKey(K.S),",
    "      s:     this.input.keyboard.addKey(K.S),\n      c:     this.input.keyboard.addKey(K.C),\n      v:     this.input.keyboard.addKey(K.V),\n      r:     this.input.keyboard.addKey(K.R),"
)

# ── 2. Add new state variables ────────────────────────────────────────────────
content = content.replace(
    "    this.lastSpecial    = 0;\n    this.specialCooldown= 15000;",
    "    this.lastSpecial    = 0;\n    this.specialCooldown= 15000;\n    this.lastSpit       = 0;\n    this.lastBoomerang  = 0;\n    this.rageMode       = false;\n    this.rageTimer      = null;\n    this.boomerangs     = [];"
)

# ── 3. Add spit / boomerang / rage triggers in _updatePlayer ─────────────────
content = content.replace(
    "    const doSpecial = Phaser.Input.Keyboard.JustDown(k.s);",
    "    const doSpecial   = Phaser.Input.Keyboard.JustDown(k.s);\n    const doSpit      = Phaser.Input.Keyboard.JustDown(k.c);\n    const doBoomerang = Phaser.Input.Keyboard.JustDown(k.v);\n    const doRage      = Phaser.Input.Keyboard.JustDown(k.r);"
)

# ── 4. Insert spit / boomerang / rage actions after bullet block ──────────────
content = content.replace(
    "    // Special (S) — Tariff Storm",
    """    // Spit (C) — Poison arc, slows and poisons enemies
    if (doSpit && time - this.lastSpit > 600) {
      this.lastSpit = time;
      const dir = p.flipX ? -1 : 1;
      const b = this.physics.add.image(p.x + dir * 40, p.y - 20, 'tx-spit');
      b.setData('dmg', this.rageMode ? 20 : 10);
      b.setData('poison', true);
      const lbl = this.add.text(b.x, b.y - 14, '💦 PTUI!', {
        fontSize: '11px', fill: '#44ff88', fontFamily: 'monospace', fontStyle: 'bold',
        stroke: '#000000', strokeThickness: 2,
      }).setOrigin(0.5).setDepth(10);
      b.setData('lbl', lbl);
      this.playerBullets.add(b);
      b.setVelocityX(dir * (this.rageMode ? 700 : 500));
      b.setVelocityY(-120);
      b.setGravityY(350);
      this.time.delayedCall(2200, () => this._destroyBullet(b));
    }

    // Boomerang (V) — comes back, hits multiple times
    if (doBoomerang && time - this.lastBoomerang > 3500) {
      this.lastBoomerang = time;
      this._launchBoomerang();
    }

    // Rage Mode (R) — 5s buff: 2x speed, 2x damage, red glow
    if (doRage && !this.rageMode) {
      this.rageMode = true;
      p.setTint(0xff4400);
      this._floatText(p.x, p.y - 80, '🔥 RAGE MODE!', '#ff4400', 28);
      this.cameras.main.shake(200, 0.015);
      if (this.rageTimer) this.rageTimer.remove();
      this.rageTimer = this.time.delayedCall(5000, () => {
        this.rageMode = false;
        if (p.active) p.clearTint();
        this._floatText(p.x, p.y - 60, 'Rage Over', '#888888', 16);
      });
    }

    // Speed boost during rage
    if (!p._isThrowing) {
      const speed = this.rageMode ? 380 : 250;
      if (goLeft)       { p.setVelocityX(-speed); }
      else if (goRight) { p.setVelocityX(speed);  }
    }

    // Special (S) — Tariff Storm"""
)

# ── Remove the old velocity lines inside _updatePlayer (now handled above) ────
content = content.replace(
    "      if (goLeft)       { p.setVelocityX(-250); p.setFlipX(true);  p.play('anim-trump-walk', true); }\n      else if (goRight) { p.setVelocityX(250);  p.setFlipX(false); p.play('anim-trump-walk', true); }",
    "      if (goLeft)       { p.setFlipX(true);  p.play('anim-trump-walk', true); }\n      else if (goRight) { p.setFlipX(false); p.play('anim-trump-walk', true); }"
)

# ── 5. Add poison effect to _onEnemyHit ──────────────────────────────────────
content = content.replace(
    "    if (e.hp <= 0) this._killEnemy(e);\n  }",
    """    // Poison dot
    if (bullet.getData('poison') && !e._poisoned) {
      e._poisoned = true;
      e.sprite.setTint(0x44ff44);
      let ticks = 0;
      const poi = this.time.addEvent({ delay: 600, repeat: 4, callback: () => {
        if (!e.sprite.active) return;
        e.hp -= 5;
        this._floatText(e.sprite.x, e.sprite.y - 70, '☠ -5', '#44ff88', 14);
        if (e.hp <= 0) { this._killEnemy(e); poi.remove(); }
        ticks++;
        if (ticks >= 4) { e._poisoned = false; if (e.sprite.active) e.sprite.clearTint(); }
      }});
    }

    if (e.hp <= 0) this._killEnemy(e);
  }"""
)

# ── 6. Add _launchBoomerang and boomerang update before _buildKeys ─────────────
content = content.replace(
    "  _spawnPowerup(x, y) {",
    """  _launchBoomerang() {
    const p = this.player;
    const dir = p.flipX ? -1 : 1;
    const b = this.physics.add.image(p.x + dir * 30, p.y - 30, 'tx-boom');
    b.setData('dmg', this.rageMode ? 40 : 25);
    b.setData('dir', dir);
    b.setData('startX', p.x);
    b.setData('returning', false);
    const lbl = this.add.text(b.x, b.y - 14, '🪃 BOOM!', {
      fontSize: '11px', fill: '#ffaa00', fontFamily: 'monospace', fontStyle: 'bold',
      stroke: '#000000', strokeThickness: 2,
    }).setOrigin(0.5).setDepth(10);
    b.setData('lbl', lbl);
    this.playerBullets.add(b);
    b.setVelocityX(dir * 550);
    b.setGravityY(-200);
    this.boomerangs.push(b);
    this._floatText(p.x, p.y - 60, '🪃 BOOMERANG!', '#ffaa00', 20);
  }

  _updateBoomerangs() {
    this.boomerangs = this.boomerangs.filter(b => b.active);
    this.boomerangs.forEach(b => {
      if (!b.active) return;
      const dir = b.getData('dir');
      const startX = b.getData('startX');
      const returning = b.getData('returning');
      // Start returning after 400px travel
      if (!returning && Math.abs(b.x - startX) > 400) {
        b.setData('returning', true);
      }
      if (b.getData('returning')) {
        const dx = this.player.x - b.x;
        b.setVelocityX(dx * 3);
        // Destroy when it reaches player
        if (Math.abs(dx) < 30 && Math.abs(this.player.y - b.y) < 60) {
          this._destroyBullet(b);
        }
      }
    });
  }

  _spawnPowerup(x, y) {"""
)

# ── 7. Call _updateBoomerangs in update loop ──────────────────────────────────
content = content.replace(
    "    this._syncBulletLabels();\n    this._updateHUD();",
    "    this._syncBulletLabels();\n    this._updateBoomerangs();\n    this._updateHUD();"
)

# ── 8. Prebake new textures: spit + boomerang ─────────────────────────────────
content = content.replace(
    "    // Death flash texture",
    """    // Spit texture (green drool ball)
    this._makeTexture('tx-spit', (g) => {
      g.fillStyle(0x22dd55, 1).fillCircle(10, 10, 10);
      g.fillStyle(0x88ffaa, 0.7).fillCircle(7, 7, 5);
      g.fillStyle(0x00ff44, 0.4).fillCircle(13, 13, 4);
    }, 20, 20);

    // Boomerang texture
    this._makeTexture('tx-boom', (g) => {
      g.fillStyle(0xffaa22).fillRect(0, 6, 36, 8);
      g.fillStyle(0xffdd88).fillRect(2, 8, 32, 4);
      g.fillStyle(0xff8800).fillCircle(0, 10, 8).fillCircle(36, 10, 8);
    }, 36, 20);

    // Death flash texture"""
)

# ── 9. Add rage-mode damage boost to player bullets ──────────────────────────
content = content.replace(
    "    if (doTariff && !p._isThrowing && time - this.lastTariff > 550) {\n      this.lastTariff = time;\n      this.tariffsLaunched++;\n      p._isThrowing = true;\n      p.play('anim-trump-throw');\n      const fx = p.x + (p.flipX ? -50 : 50);\n      this._spawnPlayerBullet('tx-tariff', fx, p.y - 28, p.flipX ? -1 : 1, 480, -60, 25, 'TARIFF!', '#ffdd44');\n    }",
    "    if (doTariff && !p._isThrowing && time - this.lastTariff > 550) {\n      this.lastTariff = time;\n      this.tariffsLaunched++;\n      p._isThrowing = true;\n      p.play('anim-trump-throw');\n      const fx = p.x + (p.flipX ? -50 : 50);\n      this._spawnPlayerBullet('tx-tariff', fx, p.y - 28, p.flipX ? -1 : 1, 480, -60, this.rageMode ? 50 : 25, 'TARIFF!', '#ffdd44');\n    }"
)

content = content.replace(
    "      this._spawnPlayerBullet('tx-bullet', fx, p.y - 24, p.flipX ? -1 : 1, 720, 80, 15, '●', '#ffffff');",
    "      this._spawnPlayerBullet('tx-bullet', fx, p.y - 24, p.flipX ? -1 : 1, this.rageMode ? 1000 : 720, 80, this.rageMode ? 30 : 15, '●', '#ffffff');"
)

# ── 10. Update footer help text ───────────────────────────────────────────────
content = content.replace(
    "'← → Move  ↑/Space Jump(x2)  Z Tariff  X Bullet  S STORM(15s)'",
    "'← → Move  ↑x2=DblJump  Z Tariff  X Bullet  C Spit☠  V Boomerang🪃  S Storm  R Rage🔥'"
)

# ── 11. Add R cooldown display to HUD ────────────────────────────────────────
content = content.replace(
    "    const scRemain = Math.max(0, this.specialCooldown - (this.game.loop.now - this.lastSpecial));",
    """    const bRemain = Math.max(0, 3500 - (this.game.loop.now - this.lastBoomerang));
    const scRemain = Math.max(0, this.specialCooldown - (this.game.loop.now - this.lastSpecial));"""
)
content = content.replace(
    "    this.specialTxt.setFill(scRemain > 0 ? '#886688' : '#44ffff');",
    """    this.specialTxt.setFill(scRemain > 0 ? '#886688' : '#44ffff');
    // rage indicator on scoreboard
    if (this.rageMode) {
      this.scoreTxt.setFill('#ff4400');
    } else {
      this.scoreTxt.setFill('#ffdd44');
    }"""
)

with open('game/tariff-wars/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('v2 patches applied!')
checks = [
    ('口水子彈 tx-spit',     'tx-spit'),
    ('口水毒素 poison',       '_poisoned'),
    ('回旋鏢 tx-boom',       'tx-boom'),
    ('回旋鏢更新邏輯',        '_updateBoomerangs'),
    ('狂暴模式 rage',         'rageMode'),
    ('C鍵觸發',               'doSpit'),
    ('V鍵觸發',               'doBoomerang'),
    ('R鍵觸發',               'doRage'),
]
for name, token in checks:
    print(f"  [{'OK' if token in open('game/tariff-wars/index.html', encoding='utf-8').read() else 'MISSING'}] {name}")
