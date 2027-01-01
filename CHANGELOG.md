# CHANGELOG

## v3.1.0 (2027-01-02)

### Improvements

- Log complete usage readings for the three newest days at debug level, to help
  identify how Frank Energy marks filled-in data
  ([#169](https://github.com/aidancopps/ha-frankenergy/issues/169)).

## v3.0.0 (2026-11-30)

### Breaking change

- The cost statistic now reports NZD instead of the previously incorrect kWh
  unit. Review existing Energy Dashboard cost configuration.

### Improvements

- Import 30 days of hourly usage via daily requests to Frank Energy's current API.
- Add credential validation/reauthentication, a latest-hour sensor, and safe debug
  diagnostics.


## v1.6.0 (2025-03-10)

### Chores

- Bump homeassistant from 2025.1.0 to 2025.1.2
  ([#10](https://github.com/aidancopps/ha-frankenergy/pull/10),
  [`f011ccb`](https://github.com/aidancopps/ha-frankenergy/commit/f011ccb2b92c8318be4db1f87a004db7795fbed2))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2025.1.0 to 2025.1.2. - [Release
  notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2025.1.0...2025.1.2)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump homeassistant from 2025.1.2 to 2025.1.4
  ([#16](https://github.com/aidancopps/ha-frankenergy/pull/16),
  [`5136803`](https://github.com/aidancopps/ha-frankenergy/commit/5136803c2a23852a28d9a69eb14af37ea54f00ca))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2025.1.2 to 2025.1.4. - [Release
  notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2025.1.2...2025.1.4)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump homeassistant from 2025.1.4 to 2025.2.4
  ([#27](https://github.com/aidancopps/ha-frankenergy/pull/27),
  [`2cdb993`](https://github.com/aidancopps/ha-frankenergy/commit/2cdb9932d9eb73e42cbaa390311318406098bf1e))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2025.1.4 to 2025.2.4. - [Release
  notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2025.1.4...2025.2.4)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump homeassistant from 2025.2.4 to 2025.2.5
  ([#31](https://github.com/aidancopps/ha-frankenergy/pull/31),
  [`4400dec`](https://github.com/aidancopps/ha-frankenergy/commit/4400dec83f9ed24c63dbf92166eec70b6d551755))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2025.2.4 to 2025.2.5. - [Release
  notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2025.2.4...2025.2.5)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/publish-action from 9.15.2 to 9.16.1
  ([#12](https://github.com/aidancopps/ha-frankenergy/pull/12),
  [`ff95282`](https://github.com/aidancopps/ha-frankenergy/commit/ff95282bc45e93521a06d10a8071bed9ac7bdcba))

Bumps
  [python-semantic-release/publish-action](https://github.com/python-semantic-release/publish-action)
  from 9.15.2 to 9.16.1. - [Release
  notes](https://github.com/python-semantic-release/publish-action/releases) -
  [Changelog](https://github.com/python-semantic-release/publish-action/blob/main/releaserc.toml) -
  [Commits](https://github.com/python-semantic-release/publish-action/compare/v9.15.2...v9.16.1)

--- updated-dependencies: - dependency-name: python-semantic-release/publish-action dependency-type:
  direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/publish-action from 9.16.1 to 9.17.0
  ([#18](https://github.com/aidancopps/ha-frankenergy/pull/18),
  [`2197541`](https://github.com/aidancopps/ha-frankenergy/commit/2197541fbcf5d6462bf9b45558523377da6a7dab))

Bumps
  [python-semantic-release/publish-action](https://github.com/python-semantic-release/publish-action)
  from 9.16.1 to 9.17.0. - [Release
  notes](https://github.com/python-semantic-release/publish-action/releases) -
  [Changelog](https://github.com/python-semantic-release/publish-action/blob/main/releaserc.toml) -
  [Commits](https://github.com/python-semantic-release/publish-action/compare/v9.16.1...v9.17.0)

--- updated-dependencies: - dependency-name: python-semantic-release/publish-action dependency-type:
  direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/publish-action from 9.17.0 to 9.19.0
  ([#21](https://github.com/aidancopps/ha-frankenergy/pull/21),
  [`42908b8`](https://github.com/aidancopps/ha-frankenergy/commit/42908b84fab23b74cb2de107abf61ca36f683bda))

Bumps
  [python-semantic-release/publish-action](https://github.com/python-semantic-release/publish-action)
  from 9.17.0 to 9.19.0. - [Release
  notes](https://github.com/python-semantic-release/publish-action/releases) -
  [Changelog](https://github.com/python-semantic-release/publish-action/blob/main/releaserc.toml) -
  [Commits](https://github.com/python-semantic-release/publish-action/compare/v9.17.0...v9.19.0)

--- updated-dependencies: - dependency-name: python-semantic-release/publish-action dependency-type:
  direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/publish-action from 9.19.0 to 9.20.0
  ([#25](https://github.com/aidancopps/ha-frankenergy/pull/25),
  [`637ee87`](https://github.com/aidancopps/ha-frankenergy/commit/637ee87caba9422e7c609e22623a007f43f61afe))

Bumps
  [python-semantic-release/publish-action](https://github.com/python-semantic-release/publish-action)
  from 9.19.0 to 9.20.0. - [Release
  notes](https://github.com/python-semantic-release/publish-action/releases) -
  [Changelog](https://github.com/python-semantic-release/publish-action/blob/main/releaserc.toml) -
  [Commits](https://github.com/python-semantic-release/publish-action/compare/v9.19.0...v9.20.0)

--- updated-dependencies: - dependency-name: python-semantic-release/publish-action dependency-type:
  direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/publish-action from 9.20.0 to 9.21.0
  ([#28](https://github.com/aidancopps/ha-frankenergy/pull/28),
  [`8f6e54e`](https://github.com/aidancopps/ha-frankenergy/commit/8f6e54e623ee1e88af14f764426276d5587c89f2))

Bumps
  [python-semantic-release/publish-action](https://github.com/python-semantic-release/publish-action)
  from 9.20.0 to 9.21.0. - [Release
  notes](https://github.com/python-semantic-release/publish-action/releases) -
  [Changelog](https://github.com/python-semantic-release/publish-action/blob/main/releaserc.toml) -
  [Commits](https://github.com/python-semantic-release/publish-action/compare/v9.20.0...v9.21.0)

--- updated-dependencies: - dependency-name: python-semantic-release/publish-action dependency-type:
  direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/python-semantic-release
  ([#11](https://github.com/aidancopps/ha-frankenergy/pull/11),
  [`cbd99f7`](https://github.com/aidancopps/ha-frankenergy/commit/cbd99f7f29c419be8b62a5b8f5e664a43687b98f))

Bumps
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release)
  from 9.15.2 to 9.16.1. - [Release
  notes](https://github.com/python-semantic-release/python-semantic-release/releases) -
  [Changelog](https://github.com/python-semantic-release/python-semantic-release/blob/master/CHANGELOG.md)
  -
  [Commits](https://github.com/python-semantic-release/python-semantic-release/compare/v9.15.2...v9.16.1)

--- updated-dependencies: - dependency-name: python-semantic-release/python-semantic-release
  dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/python-semantic-release
  ([#17](https://github.com/aidancopps/ha-frankenergy/pull/17),
  [`427eb00`](https://github.com/aidancopps/ha-frankenergy/commit/427eb00fb2f36aa33c390af8424fd97e15998c1d))

Bumps
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release)
  from 9.16.1 to 9.17.0. - [Release
  notes](https://github.com/python-semantic-release/python-semantic-release/releases) -
  [Changelog](https://github.com/python-semantic-release/python-semantic-release/blob/master/CHANGELOG.rst)
  -
  [Commits](https://github.com/python-semantic-release/python-semantic-release/compare/v9.16.1...v9.17.0)

--- updated-dependencies: - dependency-name: python-semantic-release/python-semantic-release
  dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/python-semantic-release
  ([#20](https://github.com/aidancopps/ha-frankenergy/pull/20),
  [`320423b`](https://github.com/aidancopps/ha-frankenergy/commit/320423b5ef4d017226272501bd1a4a6b74b2481a))

Bumps
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release)
  from 9.17.0 to 9.19.0. - [Release
  notes](https://github.com/python-semantic-release/python-semantic-release/releases) -
  [Changelog](https://github.com/python-semantic-release/python-semantic-release/blob/master/CHANGELOG.rst)
  -
  [Commits](https://github.com/python-semantic-release/python-semantic-release/compare/v9.17.0...v9.19.0)

--- updated-dependencies: - dependency-name: python-semantic-release/python-semantic-release
  dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/python-semantic-release
  ([#26](https://github.com/aidancopps/ha-frankenergy/pull/26),
  [`ab287fc`](https://github.com/aidancopps/ha-frankenergy/commit/ab287fcc7d9826f42b8d5c0b0f4a45b566534d32))

Bumps
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release)
  from 9.19.0 to 9.20.0. - [Release
  notes](https://github.com/python-semantic-release/python-semantic-release/releases) -
  [Changelog](https://github.com/python-semantic-release/python-semantic-release/blob/master/CHANGELOG.rst)
  -
  [Commits](https://github.com/python-semantic-release/python-semantic-release/compare/v9.19.0...v9.20.0)

--- updated-dependencies: - dependency-name: python-semantic-release/python-semantic-release
  dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump python-semantic-release/python-semantic-release
  ([#29](https://github.com/aidancopps/ha-frankenergy/pull/29),
  [`2542941`](https://github.com/aidancopps/ha-frankenergy/commit/25429411ea8f19aa23ecf33d82dd0993b844b099))

Bumps
  [python-semantic-release/python-semantic-release](https://github.com/python-semantic-release/python-semantic-release)
  from 9.20.0 to 9.21.0. - [Release
  notes](https://github.com/python-semantic-release/python-semantic-release/releases) -
  [Changelog](https://github.com/python-semantic-release/python-semantic-release/blob/master/CHANGELOG.rst)
  -
  [Commits](https://github.com/python-semantic-release/python-semantic-release/compare/v9.20.0...v9.21.0)

--- updated-dependencies: - dependency-name: python-semantic-release/python-semantic-release
  dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.8.6 to 0.9.1 ([#9](https://github.com/aidancopps/ha-frankenergy/pull/9),
  [`e029461`](https://github.com/aidancopps/ha-frankenergy/commit/e02946149f0ba0d8e1a95aba0cba69726fbb3b4c))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.8.6 to 0.9.1. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.8.6...0.9.1)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-minor ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.1 to 0.9.2 ([#13](https://github.com/aidancopps/ha-frankenergy/pull/13),
  [`d4d9e14`](https://github.com/aidancopps/ha-frankenergy/commit/d4d9e1447568c44d98b74b512d27da5fc621b2f1))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.1 to 0.9.2. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.1...0.9.2)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.2 to 0.9.3 ([#14](https://github.com/aidancopps/ha-frankenergy/pull/14),
  [`0ed586c`](https://github.com/aidancopps/ha-frankenergy/commit/0ed586c7cdf160b059eecfc76234cca09c007d66))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.2 to 0.9.3. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.2...0.9.3)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.3 to 0.9.4 ([#19](https://github.com/aidancopps/ha-frankenergy/pull/19),
  [`267de20`](https://github.com/aidancopps/ha-frankenergy/commit/267de201304187dcc7b5625277226fcb3b9cce34))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.3 to 0.9.4. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.3...0.9.4)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.4 to 0.9.6 ([#22](https://github.com/aidancopps/ha-frankenergy/pull/22),
  [`f4791a1`](https://github.com/aidancopps/ha-frankenergy/commit/f4791a127d6c320a54fe1335f233dc0c132e64cd))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.4 to 0.9.6. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.4...0.9.6)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.6 to 0.9.7 ([#30](https://github.com/aidancopps/ha-frankenergy/pull/30),
  [`be80ad3`](https://github.com/aidancopps/ha-frankenergy/commit/be80ad3fd5f343f9248bd7b4047354b35dea0987))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.6 to 0.9.7. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.6...0.9.7)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.9.7 to 0.9.9 ([#32](https://github.com/aidancopps/ha-frankenergy/pull/32),
  [`e468f04`](https://github.com/aidancopps/ha-frankenergy/commit/e468f04c84ff9e81580db96b75fa04f1c800ffae))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.9.7 to 0.9.9. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.9.7...0.9.9)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Update pip requirement from <24.4,>=21.0 to >=21.0,<25.1
  ([#15](https://github.com/aidancopps/ha-frankenergy/pull/15),
  [`42dff0f`](https://github.com/aidancopps/ha-frankenergy/commit/42dff0f3dd51c00e740dfdf35da190e6833b1b41))

Updates the requirements on [pip](https://github.com/pypa/pip) to permit the latest version. -
  [Changelog](https://github.com/pypa/pip/blob/main/NEWS.rst) -
  [Commits](https://github.com/pypa/pip/compare/21.0...25.0)

--- updated-dependencies: - dependency-name: pip dependency-type: direct:production ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

### Features

- Update README.md
  ([`3d26b6b`](https://github.com/aidancopps/ha-frankenergy/commit/3d26b6b23523708cbf10578e5071acf7e4b2bff1))


## v1.5.0 (2025-01-07)

### Chores

- Bump homeassistant from 2024.12.5 to 2025.1.0
  ([#7](https://github.com/aidancopps/ha-frankenergy/pull/7),
  [`185fa85`](https://github.com/aidancopps/ha-frankenergy/commit/185fa85c8ece96219c87ae2112afda44932cebd5))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2024.12.5 to 2025.1.0. - [Release
  notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2024.12.5...2025.1.0)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-major ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- Bump ruff from 0.8.4 to 0.8.6 ([#8](https://github.com/aidancopps/ha-frankenergy/pull/8),
  [`447db26`](https://github.com/aidancopps/ha-frankenergy/commit/447db26e5828d5a69b1d9afd17971264dd6abe25))

Bumps [ruff](https://github.com/astral-sh/ruff) from 0.8.4 to 0.8.6. - [Release
  notes](https://github.com/astral-sh/ruff/releases) -
  [Changelog](https://github.com/astral-sh/ruff/blob/main/CHANGELOG.md) -
  [Commits](https://github.com/astral-sh/ruff/compare/0.8.4...0.8.6)

--- updated-dependencies: - dependency-name: ruff dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

### Documentation

- Update readme
  ([`1982d15`](https://github.com/aidancopps/ha-frankenergy/commit/1982d15dfcf6e44aed2981148635f519be7bede9))

### Features

- Hacs changes
  ([`edea841`](https://github.com/aidancopps/ha-frankenergy/commit/edea8412ee5a650f9743d95e5d162eea29d53c02))


## v1.4.0 (2024-12-31)


## v1.3.0 (2024-12-31)

### Features

- Add new release ([#6](https://github.com/aidancopps/ha-frankenergy/pull/6),
  [`22940e0`](https://github.com/aidancopps/ha-frankenergy/commit/22940e0dafb184a6c866aeeac47c2c1905afa712))

- Try git add
  ([`613a065`](https://github.com/aidancopps/ha-frankenergy/commit/613a06557b886eae2ad7bfdf46b98b414384ab6c))


## v1.2.0 (2024-12-31)

### Chores

- Remove static versions in workflows
  ([`df764c4`](https://github.com/aidancopps/ha-frankenergy/commit/df764c4d3ac7e51f8b751e667732a9600c9b5192))

- Update dependabot config
  ([`45c4b04`](https://github.com/aidancopps/ha-frankenergy/commit/45c4b046ad10296871e295d5c206af375556bb4d))

### Continuous Integration

- Add git push
  ([`4199892`](https://github.com/aidancopps/ha-frankenergy/commit/41998920452ae8fe46757244c8c421568919fc0f))

- Add permissions
  ([`f056ad8`](https://github.com/aidancopps/ha-frankenergy/commit/f056ad87b520ebbf93376f59b0a1391227af6327))

- Added workflow updates
  ([`8ef292c`](https://github.com/aidancopps/ha-frankenergy/commit/8ef292cdb376e0f6a55af125104e9c373df3ddd4))

- Disable build
  ([`a3eb510`](https://github.com/aidancopps/ha-frankenergy/commit/a3eb510798666a8117171d15e9b135ceaafd9ec9))

- Update workflow
  ([`cbbaca7`](https://github.com/aidancopps/ha-frankenergy/commit/cbbaca70e0cd2b2ac7a4a14f6368dc98c9712986))

### Documentation

- Update docs
  ([`3d2c0c6`](https://github.com/aidancopps/ha-frankenergy/commit/3d2c0c66eee6ba4c6dc52dbd88c2d642017821db))

- Update readme ([#4](https://github.com/aidancopps/ha-frankenergy/pull/4),
  [`f3130d6`](https://github.com/aidancopps/ha-frankenergy/commit/f3130d63bd195c6c68b571839d175ab3b2099cdc))

### Features

- Bump homeassistant from 2024.12.3 to 2024.12.5
  ([#1](https://github.com/aidancopps/ha-frankenergy/pull/1),
  [`c30f4ef`](https://github.com/aidancopps/ha-frankenergy/commit/c30f4ef5a0900fc897eb2330ce0507f7afb44e00))

Bumps [homeassistant](https://github.com/home-assistant/core) from 2024.12.3 to 2024.12.5. -
  [Release notes](https://github.com/home-assistant/core/releases) -
  [Commits](https://github.com/home-assistant/core/compare/2024.12.3...2024.12.5)

--- updated-dependencies: - dependency-name: homeassistant dependency-type: direct:production

update-type: version-update:semver-patch ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>


## v1.1.0 (2024-12-02)


## v1.0.1 (2024-11-13)


## v1.0.0 (2024-10-16)

### Bug Fixes

- Deprecated method
  ([`e49712f`](https://github.com/aidancopps/ha-frankenergy/commit/e49712f32c0cf7a6874fb4403704f2ca30d1aa79))

### Features

- Update sensor name
  ([`365d672`](https://github.com/aidancopps/ha-frankenergy/commit/365d672fc72c134a138879ec48028b1598c6c96b))


## v0.0.6 (2024-09-29)

### Bug Fixes

- Logging
  ([`06baab0`](https://github.com/aidancopps/ha-frankenergy/commit/06baab0d88cf618cdffddef4a29c43be63b13dcd))


## v0.0.5 (2024-09-28)


## v0.0.4 (2024-09-28)
