# The phone

The owner wants a smartphone in the game, as in GTA: pull it up to call a taxi, message people, call them. It is about the owner's own friends. First of all the ride: not a taxi company, but a friend in a **maroon Toyota Highlander**, who used to drive everybody around. Pictures of the car will follow.

GTA is the model for the idea only. The phone, its look, sounds and texts are our own.

## Part 1: phone and ride (now)
**The phone.** It comes up from the lower right corner and the game goes on behind it; you can walk while it is up. One key takes it out and puts it away, arrows and Enter work it, Backspace goes back; mouse too. Not usable while driving fast, tumbling or falling. Home screen with time and weather of the game, signal, battery, and the apps Contacts, Messages, Map, Camera (the photo mode that exists), Settings (ring tone, wallpaper, silent). A clean, readable, modern look of our own, sharp at every resolution. On foot the character holds it in the hand and looks at it.

**The ride.**
1. Contacts, friend, *Call* or *Ask for a ride*. It rings, he picks up, says a line (text on the screen; no made-up recording of his voice).
2. Choose where to: the pin on the map, a saved place, or "just drive around".
3. The Highlander starts out of sight on a road, 150 to 400 m away, comes through real traffic by the rules, and is on the phone's map with minutes to go. It stops at the kerb beside you, hazard lights on, short honk, a message: "outside".
4. Get in (F): front or back seat. He drives there on the existing guided route code, at a normal pace, stops at lights. You look around freely, change the camera, change the radio if there is one. He talks now and then, in text: about the place you pass, the weather, the hour.
5. Skip the ride: hold a key, fade, arrive; time moves on by the length of the ride. Change the destination or say "let me out here" on the way.
6. He stops, you get out, he says goodbye and drives off, and is gone only out of sight. No fare: he is a friend. Now and then he asks for gas money, as a joke.
7. What can go wrong: no road near you (he names the nearest corner and marks it), you walk away (he waits two minutes, writes, leaves), he is hit or blocked (another way, or he starts afresh out of sight), you stand in a building, you already sit in a car. He never appears or vanishes in view, and never drives through anything or anybody.

## Part 2: friends (when the owner has said who)
`StreamingAssets/Amherst/friends.json`, readable and changeable by hand: for each friend a nickname, colour or picture, when awake, where to be found, what they drive, how they write, lines by occasion (greeting, on the way, late at night, rain, near a certain place, after a crash), and answers to choose from. The game reads it at the start; a mistake in it gives a clear message and the phone still works. Ships with one entry, "Highlander", and neutral lines. **Invent no real names, no private facts and no phone numbers.** The owner's own version stays out of git.
- Messages: threads with two or three answers to choose from, some start on their own (somebody downtown asks to meet), kept between sessions.
- Calls: ask for a ride, meet up (the friend comes walking or driving, and walks along), just talk.

## Part 3: the car
A Toyota Highlander in maroon after the owner's pictures: right generation, trim, wheels, dents, stickers, things hanging from the mirror. The licence plate is made up, never the one in a picture. Until then the game's own SUV body in maroon. The car must be one exchangeable model.

## Limits
0.2 ms per frame with the phone down, 0.5 ms with it up, no memory per frame. Off switch `-nophone14`. Saved state in one small file.

## Whose is what
- **Red and cream Triumph Bonneville T100: the player's own.** It stands at the Cherry Lane home beside the player's cars, is one of the vehicles the player can choose, and can be brought from the phone ("My vehicles") like the cars. First motorcycle to be made ridable.
- **White Acura 3.2 TL:** a friend's, who comes in it when called or met. Name only in the owner's own file.
- **Maroon Highlander:** the friend who gives rides.
- **Aluminium boat:** another friend's. It lies at the friend's lake house on Lake Wyola in Shutesbury (`town/lake/LAKE.md`).
- Interior pictures of the cars may follow; until then interiors go by public pictures of the type.

Real names stay in `friends.local.json`, which the game reads after `friends.json` and which never goes into git.
