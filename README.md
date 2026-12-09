# `actool` writes different `Assets.car` files for the same asset catalog

## Summary

- **Fault:** `actool` compiles the same asset catalog to two different `Assets.car` files.
- **Trigger:** An image set that has localized images (`"locale"` in `Contents.json`).
- **Difference:** The images are the same. The order of the localization names in the file is different.
- **Effect:** A build system with a cache (Bazel, for example) gets a different output digest. Each bundle and each test that contains the catalog misses the cache.
- **Correction:** Sort the localization blocks after `actool` runs. See [bazelbuild/rules_apple#3167](https://github.com/bazelbuild/rules_apple/pull/3167).

## Run it

You need macOS with Xcode. The script uses only `actool` and Python 3.

```sh
./repro.py        # 20 compiles
./repro.py 50     # 50 compiles
```

## What the script prints

This is the real output with Xcode 27.2. It is not correct: a correct compiler gives one file.

```
20 compiles of the same catalog, 2 different Assets.car:
   10 x 519e52aa4038  block order: it pt
   10 x ef9ed4f82dfc  block order: pt it
```

The exit code is 1 when the script finds more than one file.

## Cause

`Assets.car` is a BOM store. The `LOCALIZATIONKEYS` table has one key block and one value block for each localization name. `actool` writes these blocks in the order in which it adds the names. That order changes from one run to the next.

The two files have the same size (23,256 bytes). 10 bytes are different: the positions of the blocks in the block index, and the block numbers in the table.

`actool` has the same fault for the appearance names (`Any`, `Dark`, `Light`). See [bazelbuild/rules_apple#1863](https://github.com/bazelbuild/rules_apple/issues/1863).

## Files

| File | Content |
|---|---|
| `Assets.xcassets` | One image set, `flag`, with a default image, an `it` image and a `pt` image |
| `repro.py` | Compiles the catalog and counts the different files |

## Not known

- The cause inside `actool`.
- The result with other Xcode versions.
