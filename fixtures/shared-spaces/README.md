# One app, independent collections

Two readers install a list and keep their own records. One proposes grouping the list by author. The other publishes a version with that edit. Each reader can take the update independently.

```sh
python3 -B -m unittest discover -s tests -p test_shared_spaces.py
```

The test reads [two signed releases and an edit](portable-app-v1.json) and [synthetic collections](collections.json). It uses Node's Ed25519 verifier offline. The collections file is test input and contains no part of a release.

## Read a portable definition

Each definition has exactly these keys in the order shown for signing. The title always appears. A grouping can use an item value as a heading without repeating it in each row.

| Key | Value |
| --- | --- |
| `format` | `vapor-app-v1` |
| `id` | An entire ASCII string matching `[a-z][a-z0-9-]{0,63}` |
| `version` | A JSON integer token from 1 through 2147483647, without fraction or exponent |
| `name` | 1 to 80 Unicode scalar values |
| `itemLabel` | 1 to 40 Unicode scalar values |
| `query` | `items.list` |
| `layout` | `list`, `cards`, `date`, `tag`, or `author` |
| `fields` | An ordered array of zero to five distinct values from `note`, `url`, `date`, `tag`, and `author` |

Both labels exclude leading and trailing Unicode white space and U+FEFF at either end. They exclude C0 and C1 controls, U+007F, U+061C, U+200E to U+200F, U+2028 to U+202E, and U+2066 to U+2069 anywhere. Reject unpaired surrogates. Render labels as text.

Each file holds one UTF-8 JSON value up to 8,192 bytes. Reject duplicate keys after decoding escapes. A standalone definition can have whitespace between tokens.

## Verify the signed examples

The fixture groups three separate messages under `release`, `proposal`, and `update`. Serialize each message separately as compact UTF-8 JSON in the order below, without a final newline. Encode Unicode directly, escaping quotes and backslashes in strings.

| Format | Keys in order |
| --- | --- |
| `vapor-app-release-v1` | `format`, `publisher`, `definition`, `reusable`, `digest`, `signature` |
| `vapor-app-proposal-v1` | `format`, `contributor`, `base`, `edits`, `digest`, `signature` |

The signing input is the object ending before the `digest` and `signature` keys, with its closing brace. Compute SHA-256 as 64 lowercase hexadecimal digits, and tag public keys and signatures with their algorithm (`ed25519:` followed by 64 and 128 lowercase hexadecimal digits, respectively, or `mldsa65:` for ML-DSA-65). Reject untagged keys and signatures.

The boolean `reusable` permits choosing the release in another collection. The proposal's `base` contains `publisher`, `id`, `version`, and `digest` in that order. Its `edits` select from `name`, `itemLabel`, `layout`, and `fields` in that order and must change the named base. Publication requires a separate signature from the publisher.

## Check the two collections

The private example keeps different records, labels, and favorites through an update. The shared example copies a setup to a new address. The copy starts with its creator and no posts or invitations. Choosing the app there requires a new binding. The two spaces use the same local post identifier to catch lookups that omit the space.

The refusal cases each replace one substring of the compact first definition. Apply them independently. The tests also change signed bytes, withdraw membership, and change the audience between preview and publication.
