from patcher import inject, At

def test_inject():
    def damage_player(health, damage):
        return health - damage

    health = 100
    damage = 10

    health = damage_player(health, damage)

    assert health < 100

    @inject(damage_player, At(At.Value.HEAD))
    def negative_damage(health, damage):
        damage = damage * -1

    health = damage_player(health, damage)

    assert health == 100