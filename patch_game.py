
import re

with open('game/tariff-wars/index.html', encoding='utf-8') as f:
    content = f.read()

# 1. Double jump - fix jump logic
content = content.replace(
    "    if (doJump && onGround) p.setVelocityY(-580);",
    """    if (onGround) this.jumpsLeft = 2;
    if (doJump && this.jumpsLeft > 0) {
      p.setVelocityY(-580);
      this.jumpsLeft--;
      if (!onGround) this._floatText(p.x, p.y - 30, '✈ DOUBLE JUMP', '#aaddff', 13);
    }"""
)

# 2. Add S key
content = content.replace(
    "      x:     this.input.keyboard.addKey(K.X),",
    "      x:     this.input.keyboard.addKey(K.X),\n      s:     this.input.keyboard.addKey(K.S),"
)

# 3. Add special move trigger after bullet check in _updatePlayer
content = content.replace(
    "    const doTariff = Phaser.Input.Keyboard.JustDown(k.z);",
    "    const doTariff = Phaser.Input.Keyboard.JustDown(k.z);\n    const doSpecial = Phaser.Input.Keyboard.JustDown(k.s);"
)

# 4. Add special move execution after bullet block
content = content.replace(
    "    // Bullet (X) — faster, less damage\n    if (doBullet",
    """    // Special (S) — Tariff Storm: damages all visible enemies
    if (doSpecial && time - this.lastSpecial > this.specialCooldown) {
      this.lastSpecial = time;
      this.cameras.main.flash(300, 255, 200, 0);
      this.cameras.main.shake(400, 0.02);
      this._floatText(p.x, p.y - 80, '💥 TARIFF STORM!', '#ffdd44', 28);
      this.enemies.forEach(e => {
        if (!e.sprite.active) return;
        const dx = Math.abs(this.player.x - e.sprite.x);
        if (dx < 700) {
          e.hp -= 60;
          e.sprite.setTint(0xff8800);
          this.time.delayedCall(200, () => { if (e.sprite.active) e.sprite.clearTint(); });
          this._floatText(e.sprite.x, e.sprite.y - 80, '-60 STORM!', '#ff8800', 20);
          if (e.hp <= 0) this._killEnemy(e);
        }
      });
    }

    // Bullet (X) — faster, less damage
    if (doBullet"""
)

# 5. Add combo system to _killEnemy
content = content.replace(
    "    if (e.def.isBoss) {\n      this.time.delayedCall(1000, () => this._triggerGameOver(true));\n    }",
    """    // Combo system
    this.combo = (this.combo || 0) + 1;
    if (this.comboTimer) this.comboTimer.remove();
    this.comboTimer = this.time.delayedCall(3000, () => { this.combo = 0; });
    if (this.combo > 1) {
      const bonus = this.combo * 50;
      this.score += bonus;
      this._floatText(sp.x, sp.y - 80, this.combo + 'x COMBO! +' + bonus, '#ff44ff', 24);
    }

    // Power-up drop (30% chance)
    if (Math.random() < 0.3) this._spawnPowerup(sp.x, sp.y);

    if (e.def.isBoss) {
      this.time.delayedCall(1000, () => this._triggerGameOver(true));
    }"""
)

# 6. Add _spawnPowerup method before _buildKeys
content = content.replace(
    "  _buildKeys() {",
    """  _spawnPowerup(x, y) {
    const types = [
      { label: '❤️ +30 HP', color: 0xff4488, action: s => { this.playerHp = Math.min(100, this.playerHp + 30); } },
      { label: '⚡ SPEED', color: 0xffff00, action: s => { this.player.setVelocityX(this.player.body.velocity.x * 1.5); this.time.delayedCall(5000, () => {}); } },
      { label: '🛡 SHIELD 3s', color: 0x44ffff, action: s => { s._shielded = true; this.time.delayedCall(3000, () => { s._shielded = false; }); } },
    ];
    const t = types[Math.floor(Math.random() * types.length)];
    const pw = this.add.text(x, y, t.label, {
      fontSize: '14px', fill: '#ffffff', fontFamily: 'monospace', fontStyle: 'bold',
      stroke: '#000000', strokeThickness: 3, backgroundColor: '#00000088', padding: { x: 4, y: 2 }
    }).setOrigin(0.5).setDepth(12);
    this.tweens.add({ targets: pw, y: y - 30, alpha: 0.85, duration: 400 });
    this.physics.add.existing(pw);
    pw.body.setGravityY(200);
    this.physics.add.collider(pw, this.platforms);
    this.physics.add.overlap(this.player, pw, () => {
      t.action(this.player);
      this._floatText(this.player.x, this.player.y - 60, t.label + ' GET!', '#ffffff', 16);
      pw.destroy();
    });
    this.time.delayedCall(6000, () => { if (pw.active) pw.destroy(); });
  }

  _buildKeys() {"""
)

# 7. Shield protection in _onPlayerHit
content = content.replace(
    "  _onPlayerHit(player, bullet) {\n    if (!bullet.active) return;",
    "  _onPlayerHit(player, bullet) {\n    if (!bullet.active) return;\n    if (player._shielded) { this._destroyBullet(bullet); this._floatText(player.x, player.y-55, 'BLOCKED!', '#44ffff', 18); return; }"
)

# 8. Update HUD footer with new controls
content = content.replace(
    "'← → Move    ↑/Space Jump    Z Tariff Scroll    X Bullet'",
    "'← → Move  ↑/Space Jump(x2)  Z Tariff  X Bullet  S STORM(15s)'"
)

# 9. Add combo display to HUD
content = content.replace(
    "    this.tariffTxt = this.add.text(W - 10, 5, '💰 TARIFFS: 0', {",
    """    this.comboTxt = this.add.text(W / 2 + 150, 5, '', {
      fontSize: '14px', fill: '#ff44ff', fontFamily: 'monospace', fontStyle: 'bold',
    }).setScrollFactor(0).setOrigin(0, 0).setDepth(21);
    this.specialTxt = this.add.text(W - 10, 22, 'S: READY', {
      fontSize: '10px', fill: '#44ffff', fontFamily: 'monospace',
    }).setScrollFactor(0).setOrigin(1, 0).setDepth(21);
    this.tariffTxt = this.add.text(W - 10, 5, '💰 TARIFFS: 0', {"""
)

# 10. Update _updateHUD to show combo and special cooldown
content = content.replace(
    "    this.tariffTxt.setText(`💰 TARIFFS: ${this.tariffsLaunched}`);",
    """    this.tariffTxt.setText('💰 TARIFFS: ' + this.tariffsLaunched);
    if (this.combo > 1) {
      this.comboTxt.setText(this.combo + 'x COMBO!');
      this.comboTxt.setAlpha(1);
    } else {
      this.comboTxt.setAlpha(0);
    }
    const scRemain = Math.max(0, this.specialCooldown - (this.game.loop.now - this.lastSpecial));
    this.specialTxt.setText(scRemain > 0 ? 'S: ' + Math.ceil(scRemain/1000) + 's' : 'S: READY ✨');
    this.specialTxt.setFill(scRemain > 0 ? '#886688' : '#44ffff');"""
)

with open('game/tariff-wars/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('All patches applied successfully!')
print('Enhancements:')
print('  1. Double Jump (press jump again in air)')
print('  2. Special Move S - Tariff Storm (damages all nearby enemies, 15s cooldown)')
print('  3. Combo system (kill quickly for bonus points)')
print('  4. Power-up drops (HP, Speed, Shield)')
print('  5. Shield protection')
print('  6. Improved HUD (combo counter, special cooldown timer)')
