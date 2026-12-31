# The large update, twice a year

Around 8 to 20 June and 8 to 20 December, before the paintings run out. It brings in, all at once: hundreds of new posters, about 60 new episodes and new podcasts to search in. It is prepared quietly over several mornings on the branch `next`, and goes live in one step.

`python3 tools/stock/stock.py status` says where things stand. The full paintings are kept outside the repository, in `../stock-work`, and are thrown away at the next `fetch`.

## Goals
- After the release at least 750 free posters (4 a night for half a year).
- 60 prepared episodes in `tools/stock/batch.json`, all links checked.
- 15 or more new podcasts at the end of `tools/sources.txt`.
- 3 to 5 new ideas in `ideas.json`.
- 1 or 2 new debates in `debates.json`.

## A. Paintings, about 130 covers at a time
1. If `waiting.txt` is nearly empty or it is the first day: open https://danshef-hash.github.io/nivheret/check.html?books=1 in the cloud browser. It prints the covers that are not in `books.txt`; add those that `waiting.txt` does not have yet (one line for an author: `author: title title`).
2. `stock.py fetch 130` downloads the paintings and prints number, title, painter and year. Look at every `sheet*.jpg` with Read.
3. Choose. One line for each in `../stock-work/pick.txt`: `701 5,3 short English description`. The two numbers are the centre of the part to show, in tenths of the width and the height (5,3 fits most portraits). A third number is zoom: `701 5,4,1.4 ...`. The description says what is seen and what mood it has, in up to ten simple words, so that an episode can find its picture.
   Leave out: nudity and nearly bare bodies, corpses, blood and cruelty, Christian and pagan religious scenes (unless described `..., only for Christianity`), mocking pictures of Jews or of any people, covers with printed words, dull or very dark pictures, painters in `skip`. A known person: `..., only for an episode about him`. A church, a monk or a cross in the picture: `..., not for Judaism`.
   Copyright: only painters who died in 1955 or earlier. A new painter whose year of death you do not know for certain goes to `skip` in `painters.json`, and the painting is left out. A painter whose name is unknown is fine when the painting is from before 1900.
4. `stock.py second` looks for another, different picture inside each large painting. Look at `second*.jpg` and copy the good lines (about a third) from `second.txt` to `pick.txt` with a description of that part.
5. `stock.py cut` makes the posters. Look at every `crop*.jpg`: a face cut in half, an empty picture, a frame at the edge: fix the numbers or remove the line, and cut again. The lower third is dark on purpose: the title is written there.
6. Write the names of new painters in Hebrew in `painters.json`, then `stock.py add`. It adds to `art/`, `paintings.js`, `paintings.txt`, `made.txt` and `books.txt`, and changes the version in `sw.js`.
7. `python3 tools/check.py`, commit, push to `next`.

When the covers run out before the goal: take further parts of large paintings from earlier updates. `made.txt` says which cover each poster came from and which part was taken. Put those covers in `waiting.txt` again, and choose another part.

## B. Episodes, about 10 at a time
The rules for choosing, checking links and writing an episode are those of the nightly task, in `tools/NIGHT.md` (the main ones are also in the text of the task). Different here:
- Write to `tools/stock/batch.json`, a JSON array with the same fields as `episodes.json`. Check with `python3 tools/check.py tools/stock/batch.json`.
- A wide spread: at least 25 different podcasts, at least 15 of them new to the bank, no podcast more than 4 times; about 24 of m, 14 of h, 10 of t, 12 of s. Every idea with few episodes gets at least two.
- Use new paintings from this update. Neighbouring posters should differ.
- After pushing `next`, open check.html?all=1&ref=<commit>&file=tools/stock/batch.json: every one must say תקין.

## New ideas
The ideas of the app grow too: section 5 of `tools/NIGHT.md` says what a good idea is and how it is written in `ideas.json`. In a large update 3 to 5 join together, also when the last one is less than 14 days old, up to 60 in all. Choose first the ideas that the 60 new episodes bring with them. The keys that an episode may use in `m` are all those that `tools/shows.py` prints under IDEAS: the twenty keys in the text of the task are only the first ones.

## New debates
The screen מחלוקות sets one question between Judaism and other worlds, side by side. Daniel is glad that it grows, slowly and with sources: 1 or 2 in a large update, never more, and none if the sources are not good. Look at `debates.json` and at `const D` in index.html to see the tone.
- The question is one that touches a person's life, like מאיפה באה שמחה, and the sides truly disagree. Ripe thoughts: is it all decided beforehand (הכול צפוי והרשות נתונה, the Stoics, Islam, karma); what is a rich person; what does a person owe a stranger; what remains after death; is silence better than speech.
- One line in `debates.json`: {"id":"english word","k":"subject in Hebrew","q":"one short question?","img":"a free painting for the Jewish side, never a Christian or pagan picture","j":{the Jewish side},"w":[two to four other worlds],"h":"קושיה: a hard question that is left open, also against the Jewish side","pics":{},"added":"YYYY-MM-DD"}. When it fits an idea of the app, id is the key of that idea, and the debate shows on the idea's page.
- A side: "n" the name of the world (not for j), "s" its answer in a few words, "v" what it says, "l" what that means in daily life, "b" what a believer would say, "src" the book and the place in it, "e" the id of an episode in the bank that lets one hear this side, or empty. At least two sides have an episode; three is better.
- Worlds that already have a picture are those in `const WORLD`. Another one needs a free painting in "pics": {"שם העולם":"p123"}.
- Every "v" stands on a source that you opened in this run, in a primary text or a serious work about it: the exact place goes into "src". If you did not see it, leave the side out. "b" is written by you and is never a quotation: the page says so.
- Write each side as its own people would be glad to say it. No side is a straw man, no side wins, no mocking of a faith. For a dispute inside Judaism say that there is one.
- Plain short Hebrew. `tools/check.py` checks lengths, sources, episodes and pictures. Then open the site after the release at #d-<id>, and look at every pair.

## C. Release, once all goals are met, or on the 20th with whatever is ready
1. `git fetch`, merge `origin/main` into `next` (the night task keeps adding to `episodes.json`: keep all of its entries), `stock.py release`, `tools/check.py`, commit.
2. Open check.html?all=1&ref=<commit>: every new episode must say תקין. Remove one that does not.
3. Push to `main`. Wait for the site to be rebuilt, open it, see the new episodes and that posters load.
4. The version inside Claude: `stock.py packs ../packs 123` (the number of the last file that is there now, since it may be half full), then publish_files on the artifact with `paintings.js` and those `pk/<number>.json`, with base_version from get_artifact. Nothing else is changed there. Then write the new episodes to its database, and each new idea to the collection ideas: ideas/<k>, its data without the field k, and each new debate to the collection debates: debates/<id>, its data without the field id.
5. Tell Daniel, see the task.
