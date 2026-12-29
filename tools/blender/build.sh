#!/usr/bin/env bash
# Builds every model from code into assets/models/ (do not edit those by hand).
# Usage: tools/blender/build.sh [script.py ...]   or with names for the script: tools/blender/build.sh "penguins.py kaniek king"
set -euo pipefail
cd "$(dirname "$0")"
scripts=("$@")
(( ${#scripts[@]} )) || scripts=(penguins.py scenery.py enclosure.py "enclosure.py 1" "enclosure.py 2" toys.py eggs.py slide.py slide_mountain.py slide_aurora.py slide_cave.py slide_pirate.py slide_candy.py race.py treasure.py places.py wear_head.py wear_head_2.py wear_head_3.py wear_body.py wear_body_2.py pets_land.py pets_land_2.py pets_sea.py pets_sea_2.py decor.py decor_2.py house.py furniture_0.py furniture_1.py furniture_2.py furniture_3.py arena.py battle_props.py battle_heaven.py battle_night.py battle_silly.py battle_ladies.py battle_buddies.py battle_team.py battle_kaniek.py battle_kitchen.py battle_magic.py battle_sport.py battle_treasure.py battle_gadgets.py arena_2.py arena_3.py floe_kit.py floe_toys.py floe_toys_2.py floe_north.py floe_north_2.py floe_south.py floe_south_2.py floe_castle.py floe_port.py floe_candy.py floe_gliders.py floe_outfits.py floe_treasures.py floe_boss.py floe_park.py floe_volcano.py floe_space.py floe_catfish.py football_ball.py football_keepers.py football_things.py stadium_snow.py stadium_aurora.py stadium_candy.py stadium_pirate.py kart_things.py kart_prizes.py kart_movers.py kart_cars.py kart_cars_2.py kart_cars_3.py kart_looks.py kart_stickers.py kart_town.py kart_room.py kart_dino.py kart_space.py kart_village.py kart_mountain.py kart_carpet.py kart_desk.py kart_falls.py kart_bones.py kart_moon.py kart_station.py "kart_arena.py snow" "kart_arena.py room" "kart_arena.py dino" "kart_arena.py space" sea_ships.py sea_crew.py sea_creatures.py sea_rivals.py sea_things.py sea_islands.py sea_scenery.py sea_rooms.py factory_parts.py factory_goods.py factory_machines.py factory_inventions.py factory_halls.py factory_range.py factory_dock.py tiny.py flock_things.py flock_lands.py flock_finale.py dance_props.py trail_things.py trail_forest.py trail_park.py trail_volcano.py trail_space.py)
for script in "${scripts[@]}"; do
    read -r file names <<<"$script"
    # shellcheck disable=SC2086
    blender --background --python-exit-code 1 --python "$file" ${names:+-- $names} 2>&1 | grep -E "^model|Error|File \"|line " || true
done
