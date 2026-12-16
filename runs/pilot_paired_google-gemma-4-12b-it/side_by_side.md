# Pilot side-by-side (pilot_paired_google-gemma-4-12b-it)

Free-running games diverge after the first difference; read them for format bugs (e.g. the TWM failing on simple steps like `open fridge`).

## seed 1000
### real: won=False end=budget steps=20
 1. `> open antique trunk`  
    You open the antique trunk, revealing an old key.
 2. `> take old key`  
    You take the old key from the antique trunk.
 3. `> go east`  
    You have to open the wooden door first.
 4. `> unlock wooden door with old key`  
    You unlock wooden door.
 5. `> go east`  
    You have to open the wooden door first.
 6. `> open wooden door`  
    You open wooden door.
 7. `> go east`  
    -= Kitchen =- / Well how about that, you are in a place we're calling a kitchen. /  / You can see a closed refrigerator here. You smell a sickening smell, and follow it to a counter. But oh no! there's nothing on this piece of garbage. You move on, clearly done caring about your TextWorld experience. Look out! It's a- oh, never mind, it's just a stove. The stove is ordinary. Looks like someone's already been here and taken everything off it, though. Hm. Oh well You can make out a kitchen island. Now why would someone leave that there? The kitchen island is typical. On the kitchen island you see a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an exit to the north. Don't worry, it is unblocked. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 8. `> open refrigerator`  
    You open the refrigerator, revealing a milk and a lettuce.
 9. `> examine kitchen island`  
    The kitchen island is undependable. /  / On the kitchen island is a note.
10. `> take note from kitchen island`  
    You take the note from the kitchen island.
11. `> go west`  
    -= Bedroom =- / You are in a bedroom. A typical one. /  / You see a closed chest drawer. You lean against the wall, inadvertently pressing a secret button. The wall opens up to reveal an antique trunk. There's something strange about this thing being here, but you don't have time to worry about that now. The antique trunk is empty! What a waste of a day! You can see a king-size bed. However, the king-size bed, like an empty king-size bed, has nothing on it. It would have been so cool if there was stuff on the king-size bed! oh well. /  / There is an open wooden door leading east.
12. `> open chest drawer`  
    You open the chest drawer.
13. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
14. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
15. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
16. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
17. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
18. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
19. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to break. It is open.
20. `> open antique trunk`  
    That's already open.

### sim: won=True end=won steps=8
 1. `> open antique trunk`  
    You open the antique trunk, revealing a note.
 2. `> open chest drawer`  
    You open the chest drawer, revealing a half of a bag of chips.
 3. `> take half of a bag of chips`  
    You take the half of a bag of chips from the chest drawer.
 4. `> inventory`  
    You are carrying: / a half of a bag of chips / a note
 5. `> go east`  
    -= Kitchen =- / You are in a kitchen. A normal one. /  / You can make out a refrigerator. You can make out a counter. The counter is usual. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can make out a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 6. `> examine stove`  
    The stove looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 7. `> open stove`  
    You open the stove, revealing a bell pepper.
 8. `> put half of a bag of chips on stove`  
    You put the half of a bag of chips on the stove. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 2 out of a possible 3, in 9 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

## seed 1001
### real: won=True end=won steps=15
 1. `> open chest drawer`  
    You open the chest drawer.
 2. `> examine chest drawer`  
    The chest drawer looks strong, and impossible to destroy. You can see inside it.
 3. `> take everything from chest drawer`  
    The chest drawer is empty.
 4. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to destroy. It is closed.
 5. `> open antique trunk`  
    You open the antique trunk, revealing an old key.
 6. `> take old key`  
    You take the old key from the antique trunk.
 7. `> go east`  
    You have to open the wooden door first.
 8. `> unlock wooden door with old key`  
    You unlock wooden door.
 9. `> go east`  
    You have to open the wooden door first.
10. `> open wooden door`  
    You open wooden door.
11. `> go east`  
    -= Kitchen =- / Well, here we are in a kitchen. Okay, just remember what you're here to do, and everything will go great. /  / You make out a refrigerator. You make out a counter. The counter is normal. However, the counter, like an empty counter, has nothing on it. You rest your hand against a wall, but you miss the wall and fall onto a stove. The stove is standard. But the thing is empty, unfortunately. Aw, here you were, all excited for there to be things on it! You can see a kitchen island. You see a note on the kitchen island. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You don't like doors? Why not try going south, that entranceway is unguarded. /  / Your score has just gone up by one point.
12. `> examine refrigerator`  
    The refrigerator looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
13. `> open refrigerator`  
    You open the refrigerator, revealing an apple and a lettuce.
14. `> take lettuce from refrigerator`  
    You take the lettuce from the refrigerator. /  / Your score has just gone up by one point.
15. `> put lettuce on stove`  
    You put the lettuce on the stove. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 3 out of a possible 3, in 15 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

### sim: won=True end=won steps=11
 1. `> open chest drawer`  
    You open the chest drawer, revealing a note.
 2. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 3. `> open antique trunk`  
    You open the antique trunk, revealing a bell pepper.
 4. `> go east`  
    -= Kitchen =- / You are in a kitchen. A normal one. /  / You can see a refrigerator. You can make out a counter. The counter is usual. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 5. `> open refrigerator`  
    You open the refrigerator, revealing a tomato plant and a milk.
 6. `> examine kitchen island`  
    The kitchen island is standard. On the kitchen island you can see a note.
 7. `> go north`  
    -= Backyard =- / You find yourself in a backyard. A normal one. You begin to take stock of what's here. /  / You can make out a set of chairs. The set of chairs is normal. But the thing is empty, unfortunately. You can see a bbq. The bbq is normal. But the thing is empty, unfortunately. You can see a patio table. The patio table is normal. But the thing is empty, unfortunately. /  / There is an open screen door leading east. You need an unguarded exit? You should try going south.
 8. `> go south`  
    -= Garden =- / You arrive in a garden. A standard one. You begin to take stock of what's here. /  / You need an unguarded exit? You should try going north. /  / There is a lettuce, a tomato plant, a milk and a shovel on the floor.
 9. `> take lettuce`  
    You pick up the lettuce from the ground. /  / Your score has just gone up by one point.
10. `> go north`  
    -= Backyard =- / You find yourself in a backyard. A normal one. You begin to take stock of what's here. /  / You can make out a set of chairs. The set of chairs is normal. But the thing is empty, unfortunately. You can see a bbq. The bbq is normal. But the thing is empty, unfortunately. You can see a patio table. The patio table is normal. But the thing is empty, unfortunately. /  / There is an open screen door leading east. You need an unguarded exit? You should try going south.
11. `> put lettuce on bbq`  
    You put the lettuce on the bbq. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 3 out of a possible 3, in 12 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

## seed 1002
### real: won=False end=budget steps=20
 1. `> open chest drawer`  
    You open the chest drawer.
 2. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to break. It is closed.
 3. `> open antique trunk`  
    You open the antique trunk, revealing an old key.
 4. `> take old key`  
    You take the old key from the antique trunk.
 5. `> go east`  
    You have to open the wooden door first.
 6. `> unlock wooden door with old key`  
    You unlock wooden door.
 7. `> go east`  
    You have to open the wooden door first.
 8. `> open wooden door`  
    You open wooden door.
 9. `> go east`  
    -= Kitchen =- / You find yourself in a typical kind of place. That is to say, you're in a kitchen. /  / You make out a closed refrigerator in the corner. You make out a counter. But the thing is empty, unfortunately. You swear loudly. Oh wow! Is that what I think it is? It is! It's a stove. But the thing hasn't got anything on it. Were you looking for a kitchen island? Because look over there, it's a kitchen island. On the kitchen island you make out a note. Now that's what I call TextWorld! /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. There is an unguarded exit to the south. /  / Your score has just gone up by one point.
10. `> open refrigerator`  
    You open the refrigerator, revealing an apple and a bell pepper.
11. `> take bell pepper`  
    You take the bell pepper from the refrigerator.
12. `> examine note`  
    The dinner is almost ready! It's only missing a grilled lettuce.
13. `> go north`  
    -= Bathroom =- / You find yourself in a bathroom. A standard one. /  / You see a toilet. There's something strange about this thing being here, but you don't have time to worry about that now. A closed usual looking bath is nearby. You make out a sink. On the sink you see a toothbrush. /  / You need an unblocked exit? You should try going south.
14. `> go south`  
    -= Kitchen =- / You find yourself in a typical kind of place. That is to say, you're in a kitchen. /  / You make out an opened refrigerator in the corner. The refrigerator contains an apple. You make out a counter. But the thing is empty, unfortunately. You swear loudly. Oh wow! Is that what I think it is? It is! It's a stove. But the thing hasn't got anything on it. Were you looking for a kitchen island? Because look over there, it's a kitchen island. On the kitchen island you make out a note. Now that's what I call TextWorld! /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. There is an unguarded exit to the south.
15. `> go west`  
    -= Bedroom =- / You arrive in a bedroom. An usual one. /  / You can see a chest drawer. The chest drawer is empty! What a waste of a day! You can see an antique trunk. The antique trunk is empty, what a horrible day! You see a king-size bed. Why don't you take a picture of it, it'll last longer! The king-size bed is usual. Looks like someone's already been here and taken everything off it, though. It would have been so cool if there was stuff on the king-size bed. /  / There is an open wooden door leading east.
16. `> go east`  
    -= Kitchen =- / You find yourself in a typical kind of place. That is to say, you're in a kitchen. /  / You make out an opened refrigerator in the corner. The refrigerator contains an apple. You make out a counter. But the thing is empty, unfortunately. You swear loudly. Oh wow! Is that what I think it is? It is! It's a stove. But the thing hasn't got anything on it. Were you looking for a kitchen island? Because look over there, it's a kitchen island. On the kitchen island you make out a note. Now that's what I call TextWorld! /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. There is an unguarded exit to the south.
17. `> go west`  
    -= Bedroom =- / You arrive in a bedroom. An usual one. /  / You can see a chest drawer. The chest drawer is empty! What a waste of a day! You can see an antique trunk. The antique trunk is empty, what a horrible day! You see a king-size bed. Why don't you take a picture of it, it'll last longer! The king-size bed is usual. Looks like someone's already been here and taken everything off it, though. It would have been so cool if there was stuff on the king-size bed. /  / There is an open wooden door leading east.
18. `> go east`  
    -= Kitchen =- / You find yourself in a typical kind of place. That is to say, you're in a kitchen. /  / You make out an opened refrigerator in the corner. The refrigerator contains an apple. You make out a counter. But the thing is empty, unfortunately. You swear loudly. Oh wow! Is that what I think it is? It is! It's a stove. But the thing hasn't got anything on it. Were you looking for a kitchen island? Because look over there, it's a kitchen island. On the kitchen island you make out a note. Now that's what I call TextWorld! /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. There is an unguarded exit to the south.
19. `> take lettuce from refrigerator`  
    You can't see any such thing.
20. `> examine refrigerator`  
    The refrigerator looks strong, and impossible to destroy. It is open. /  / In the refrigerator is an apple.

### sim: won=True end=won steps=16
 1. `> open chest drawer`  
    You open the chest drawer, revealing a note.
 2. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 3. `> open antique trunk`  
    You open the antique trunk, revealing a bell pepper.
 4. `> go east`  
    -= Kitchen =- / You are in a kitchen. A normal one. /  / You can see a refrigerator. You can see a counter. The counter is normal. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 5. `> open refrigerator`  
    You open the refrigerator, revealing a tomato plant and a milk.
 6. `> take tomato plant`  
    You take the tomato plant from the refrigerator. /  / Your score has just gone up by one point.
 7. `> go north`  
    -= Kitchen Island =- / You are in a kitchen island. An usual kind of place. You begin to take stock of what's here. /  / You see a note on the kitchen island. You shudder, but continue examining the room. You see a half of a bag of chips. You shudder, but continue examining the room. You see a milk. You shudder, but continue examining the room. You see a refrigerator. You can't wait to tell the folks at home about this! You see a counter. The counter is normal. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is an open screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. You need an unguarded exit? You should try going south.
 8. `> go east`  
    -= Backyard =- / You arrive in a backyard. A normal one. /  / You can see a set of chairs. The set of chairs is normal. But the thing is empty, unfortunately. You can see a bbq. The bbq is normal. But the thing is empty, unfortunately. You can see a patio table. The patio table is normal. But the thing is empty, unfortunately. /  / There is an open screen door leading west. You need an unblocked exit? You should try going south.
 9. `> examine bbq`  
    The bbq looks strong, and impossible to destroy. It is empty.
10. `> go west`  
    -= Kitchen Island =- / You are in a kitchen island. An usual kind of place. You begin to take stock of what's here. /  / You see a note on the kitchen island. You shudder, but continue examining the room. You see a half of a bag of chips. You shudder, but continue examining the room. You see a milk. You shudder, but continue examining the room. You see a refrigerator. You can't wait to tell the folks at home about this! You see a counter. The counter is normal. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is an open screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. You need an unguarded exit? You should try going south.
11. `> open refrigerator`  
    You open the refrigerator, revealing a tomato plant and a milk.
12. `> go west`  
    -= Kitchen =- / You are in a kitchen. A normal one. /  / You can see a refrigerator. You can see a counter. The counter is normal. But the thing is empty, unfortunately. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is an open screen door leading east. There is an open wooden door leading west. There is an unguarded exit to the north. You need an unguarded exit? You should try going south.
13. `> open refrigerator`  
    You open the refrigerator, revealing a tomato plant and a milk.
14. `> take lettuce from refrigerator`  
    You take the lettuce from the refrigerator. /  / Your score has just gone up by one point.
15. `> go east`  
    -= Backyard =- / You arrive in a backyard. A normal one. /  / You can see a set of chairs. The set of chairs is normal. But the thing is empty, unfortunately. You can see a bbq. The bbq is normal. But the thing is empty, unfortunately. You can see a patio table. The patio table is normal. But the thing is empty, unfortunately. /  / There is an open screen door leading west. You need an unblocked exit? You should try going south.
16. `> put lettuce on bbq`  
    You put the lettuce on the bbq. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 4 out of a possible 4, in 17 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

## seed 1003
### real: won=False end=budget steps=20
 1. `> open antique trunk`  
    You open the antique trunk, revealing an old key.
 2. `> unlock chest drawer with old key`  
    You need to take the old key first.
 3. `> take old key from antique trunk`  
    You take the old key from the antique trunk.
 4. `> unlock chest drawer with old key`  
    That's unlocked at the moment.
 5. `> open chest drawer`  
    You open the chest drawer.
 6. `> look`  
    -= Bedroom =- / You find yourself in a bedroom. A normal one. You try to gain information on your surroundings by using a technique you call "looking." /  / You see an opened chest drawer in the corner. Empty! What kind of nightmare TextWorld is this? You see a gleam over in a corner, where you can see an antique trunk. What a letdown! The antique trunk is empty! You can see a king-size bed. But there isn't a thing on it. /  / There is a closed wooden door leading east.
 7. `> go east`  
    You have to open the wooden door first.
 8. `> look`  
    -= Bedroom =- / You find yourself in a bedroom. A normal one. You try to gain information on your surroundings by using a technique you call "looking." /  / You see an opened chest drawer in the corner. Empty! What kind of nightmare TextWorld is this? You see a gleam over in a corner, where you can see an antique trunk. What a letdown! The antique trunk is empty! You can see a king-size bed. But there isn't a thing on it. /  / There is a closed wooden door leading east.
 9. `> open wooden door`  
    You have to unlock the wooden door with the old key first.
10. `> unlock wooden door with old key`  
    You unlock wooden door.
11. `> go east`  
    You have to open the wooden door first.
12. `> open wooden door`  
    You open wooden door.
13. `> go east`  
    -= Kitchen =- / You are in a kitchen. A standard kind of place. You decide to start listing off everything you see in the room, as if you were in a text adventure. /  / You can make out a closed usual looking refrigerator in the room. You lean against the wall, inadvertently pressing a secret button. The wall opens up to reveal a counter. The counter is standard. But there isn't a thing on it. What, you think everything in TextWorld should have stuff on it? You can see a stove. The stove is usual. The stove appears to be empty. It would have been so cool if there was stuff on the stove. You can see a kitchen island. You see a note on the kitchen island. Now that's what I call TextWorld! /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You don't like doors? Why not try going south, that entranceway is unguarded. /  / Your score has just gone up by one point.
14. `> take note from kitchen island`  
    You take the note from the kitchen island.
15. `> go north`  
    -= Bathroom =- / You are in a bathroom. An ordinary one. /  / You make out a closed toilet. You can see a bath. Oh wow! Is that what I think it is? It is! It's a sink. The sink is normal. On the sink you can see a toothbrush. /  / You need an unguarded exit? You should try going south.
16. `> take toothbrush from sink`  
    You take the toothbrush from the sink.
17. `> go south`  
    -= Kitchen =- / You are in a kitchen. A standard kind of place. You decide to start listing off everything you see in the room, as if you were in a text adventure. /  / You can make out a closed usual looking refrigerator in the room. You lean against the wall, inadvertently pressing a secret button. The wall opens up to reveal a counter. The counter is standard. But there isn't a thing on it. What, you think everything in TextWorld should have stuff on it? You can see a stove. The stove is usual. The stove appears to be empty. It would have been so cool if there was stuff on the stove. You can see a kitchen island. The kitchen island appears to be empty. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You don't like doors? Why not try going south, that entranceway is unguarded.
18. `> open screen door`  
    You open screen door. /  / Your score has just gone up by one point.
19. `> go east`  
    -= Backyard =- / You're now in a backyard. /  / You lean against the wall, inadvertently pressing a secret button. The wall opens up to reveal a set of chairs. Looks like someone's already been here and taken everything off it, though. You can see a bbq. The bbq is ordinary. The bbq appears to be empty. This always happens! Look over there! a patio table. The patio table appears to be empty. /  / There is an open screen door leading west. There is an exit to the south. Don't worry, it is unblocked.
20. `> go south`  
    -= Garden =- / You've stumbled into a typical room. Your mind races to think of what kind of room would be typical. And then it hits you. Of course. You're in the garden. /  / There is an exit to the north. Don't worry, it is unguarded. /  / There is a tomato plant, a lettuce, an apple and a shovel on the floor.

### sim: won=True end=won steps=9
 1. `> open antique trunk`  
    You open the antique trunk, revealing a note.
 2. `> open chest drawer`  
    You open the chest drawer, revealing a half of a bag of chips.
 3. `> go east`  
    -= Kitchen =- / You are in a kitchen. A standard one. /  / You can see a refrigerator. You can make out a counter. The counter is usual. But the thing is empty. You can see a stove. The stove is normal. But the thing is empty, unfortunately. You can see a kitchen island. The kitchen island is normal. On the kitchen island you can see a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 4. `> examine refrigerator`  
    The refrigerator looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 5. `> open refrigerator`  
    You open the refrigerator, revealing a tomato plant and a milk.
 6. `> take tomato plant`  
    You take the tomato plant from the refrigerator. /  / Your score has just gone up by one point.
 7. `> examine stove`  
    The stove is ordinary. The stove appears to be empty.
 8. `> inventory`  
    You are carrying: / A tomato plant / A half of a bag of chips / A note
 9. `> put tomato plant on stove`  
    You put the tomato plant on the stove. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 3 out of a possible 3, in 10 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

## seed 1004
### real: won=False end=budget steps=20
 1. `> open chest drawer`  
    You open the chest drawer, revealing an old key.
 2. `> take old key from chest drawer`  
    You take the old key from the chest drawer.
 3. `> go east`  
    You have to open the wooden door first.
 4. `> unlock wooden door with old key`  
    You unlock wooden door.
 5. `> go east`  
    You have to open the wooden door first.
 6. `> open wooden door`  
    You open wooden door.
 7. `> go east`  
    -= Kitchen =- / You are in a kitchen. An usual one. /  / You make out a refrigerator. Wow, isn't TextWorld just the best? You see a counter. Wow, isn't TextWorld just the best? The counter is ordinary. But the thing is empty. What's that over there? It looks like it's a stove! Unfortunately, there isn't a thing on it. You swear loudly. You make out a kitchen island. Now why would someone leave that there? On the kitchen island you can make out a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unguarded exit? You should try going north. You don't like doors? Why not try going south, that entranceway is unguarded. /  / Your score has just gone up by one point.
 8. `> open refrigerator`  
    You open the refrigerator, revealing a bell pepper and a lettuce.
 9. `> take bell pepper from refrigerator`  
    You take the bell pepper from the refrigerator.
10. `> examine kitchen island`  
    The kitchen island is undependable. /  / On the kitchen island is a note.
11. `> take note from kitchen island`  
    You take the note from the kitchen island.
12. `> go north`  
    -= Bathroom =- / You arrive in a bathroom. A normal one. You can barely contain your excitement. /  / You see a closed toilet. Look over there! a bath. You see a sink. You see a toothbrush on the sink. /  / There is an unblocked exit to the south.
13. `> go south`  
    -= Kitchen =- / You are in a kitchen. An usual one. /  / You make out a refrigerator. Wow, isn't TextWorld just the best? The refrigerator contains a lettuce. You see a counter. Wow, isn't TextWorld just the best? The counter is ordinary. But the thing is empty. What's that over there? It looks like it's a stove! Unfortunately, there isn't a thing on it. You swear loudly. You make out a kitchen island. Now why would someone leave that there? Looks like someone's already been here and taken everything off it, though. You move on, clearly upset with TextWorld. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unguarded exit? You should try going north. You don't like doors? Why not try going south, that entranceway is unguarded.
14. `> open refrigerator`  
    That's already open.
15. `> take lettuce from refrigerator`  
    You take the lettuce from the refrigerator.
16. `> go west`  
    -= Bedroom =- / You're now in the bedroom. /  / You make out a chest drawer. The chest drawer is empty, what a horrible day! You make out an antique trunk. Wow, isn't TextWorld just the best? You can make out a king-size bed. The king-size bed is ordinary. Unfortunately, there isn't a thing on it. /  / There is an open wooden door leading east.
17. `> open antique trunk`  
    You open the antique trunk.
18. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to crack. You can see inside it.
19. `> examine antique trunk`  
    The antique trunk looks strong, and impossible to crack. You can see inside it.
20. `> take milk from antique trunk`  
    You can't see any such thing.

### sim: won=True end=won steps=9
 1. `> open chest drawer`  
    You open the chest drawer, revealing a note.
 2. `> open antique trunk`  
    You open the antique trunk, revealing a bell pepper.
 3. `> go east`  
    -= Kitchen =- / You find yourself in a kitchen. A normal one. /  / You can see a refrigerator. You can make out a counter. The counter is normal. But the thing is empty. You can make out a stove. The stove is normal. But the thing is empty, unfortunately. You can make out a kitchen island. The kitchen island is normal. On the kitchen island you can make out a note. /  / There is a closed screen door leading east. There is an open wooden door leading west. You need an unblocked exit? You should try going north. You need an unguarded exit? You should try going south. /  / Your score has just gone up by one point.
 4. `> open refrigerator`  
    You open the refrigerator, revealing a milk and a tomato plant.
 5. `> take milk from refrigerator`  
    You take the milk from the refrigerator. /  / Your score has just gone up by one point.
 6. `> examine stove`  
    The stove looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 7. `> open stove`  
    You open the stove, revealing a bell pepper and a half of a bag of chips.
 8. `> examine milk`  
    The milk looks strong, and impossible to destroy. You can't see inside it because the lid's in your way.
 9. `> put milk on stove`  
    You put the milk on the stove. /  / Your score has just gone up by one point. /  / *** The End *** /  / You scored 3 out of a possible 3, in 10 turns. /  / Would you like to RESTART, RESTORE a saved game, QUIT or UNDO the last command?

