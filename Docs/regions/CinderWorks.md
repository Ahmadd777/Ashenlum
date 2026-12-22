# Cinder Works: the plan

## The idea

**The great furnace is dead. The Light Bolt starts it again, and the heat is only a danger to those who are still whole.**

- **Hot floors** glow, then burn (12). Below 33% health they do nothing: you already burn hotter. So a wounded
  player walks roads a healthy one cannot. That is the game's hook, as ground.
- **Igniters** are cold furnace eyes. Only the Light Bolt lights them, for good.
- **Steam vents** throw you up. Each waits for an igniter. Both arms lit, the great vent under the furnace blows.

## The map

```
 [9 EMBER VAULT]====hot====[4 THE BOILER, top]--[7 BELLOWS BRIDGE]--[8 LAST REST]--(the Warden's door)
                             | great vent
 [1 Cold Gate]-[2 Slag Walk]-[3 First Vent]--[4 rest, balcony]==hot==[6b hot flue]
                  ^ vent         |                    ^ vent
        [5b igniter A]-[5 Grub Tunnels]-[4 floor]-[6 BAT FLUE igniter B]
                                 [10 slag vault] under the cracked floor
```

| # | Room | Area (x, y) | Job |
| --- | --- | --- | --- |
| 1 | Cold Gate | -12..30, 0..7 | Quiet way in from the Mire |
| 2 | Slag Walk | 31..70, 0..12 | Teach the hot floor. Both strips can be jumped |
| 3 | First Vent | 71..89, 0..26 | Teach igniter and vent |
| 4 | The Boiler | 90..150, -14..40 | Hub and landmark. Rest on the balcony |
| 5 | Grub Tunnels | 18..89, -20..-3 | Furnace Grub alone, then on hot floor. Igniter A opens a vent back to 2 |
| 6 | Bat Flue | 151..200, -18..20 | Spark Bats over slag. Igniter B opens a vent to the hot flue, a short way home for the wounded |
| 7 | Bellows Bridge | 151..195, 25..43 | Bellows Golem on an island: its wind pushes you into the slag, a dash cuts through |
| 8 | Last Rest | 196..216, 30..37 | Rest, and the boss's door |
| 9 | Ember Vault | 60..89, 30..35 | Secret: 23 units of floor that never cools. Strength |
| 10 | Slag Vault | 106..118, -26..-17 | Secret: Light Dive. Money |

Nothing here needs more than Dash and Light Bolt. 

## The Forge Warden (`ForgeWarden.cs`, room x 217 to 266)

A shoebill smith with his forge in his breast. 230 health, three phases (68%, 34%).

| Move | Phase | Answer |
| --- | --- | --- |
| Slam | 1 | jump the fire that runs along the floor, strike while the hammer is stuck |
| Stoke | 1 | a Light Bolt into the open door: the forge backfires, he staggers 2.8 s and takes half more |
| Belt | 2 | the floor rolls and turns round between blows |
| Leap | 2 | the mark follows until he leaves the floor, then it is a promise |
| Heat | 3 | every other plate glows, then the others. Below a third of health they do nothing |

Test: `Playtest.Warden("stand" or "fight", seconds, share of health)`. A clumsy script beats him in 61 s and loses 380 health.
He gives Wall Jump, and the shaft behind him needs it at once. The door on top leads to Ashfall.
