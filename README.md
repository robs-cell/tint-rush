# Tint Rush

A paint store counter game for the browser. Mix the color, hammer the lid on, shake it, and slide it over before the customer walks out.

Play: https://robs-cell.github.io/tint-rush/

On an iPad, open that link in Safari, tap Share, then **Add to Home Screen**.

## Putting out a new version

`main` is what players get.

```
python3 tools/update.py <folder with the new index.html and art/> <version, such as 0.14.0>
git add -A && git commit -m "v0.14.0" && git push origin main
```

The script raises the build number, so copies already installed show "Build N is ready" on the menu. Stars and money are kept.
`index.html`, `art/`, `sw.js` and `version.json` are written by the script. Change `app/`, `tools/`, `icons/` or `fonts/` by hand, then run the script again.

Fonts: Lilita One and Nunito, both under the SIL Open Font License.
