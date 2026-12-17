# CHANGELOG


## v1.5.0 (2026-12-17)

### Bug Fixes

- **cache**: Fall back to a temporary directory when the cache is not writable
  ([`7792420`](https://github.com/bec-project/bec_qthemes/commit/7792420239b200ff3000d3a33dc967368a503e7e))

- **cache**: Write icon files atomically
  ([`28df860`](https://github.com/bec-project/bec_qthemes/commit/28df8608ffa6fc0259dab0db313ad0f834d15fbb))

- **editor**: Apply through the shared path so widgets follow its changes
  ([`4a7bf82`](https://github.com/bec-project/bec_qthemes/commit/4a7bf8272190fa12de0bc02f1b74bcdffba7acb3))

- **editor**: Free the color dialog after each pick
  ([`e1b8bfc`](https://github.com/bec-project/bec_qthemes/commit/e1b8bfc42d0d1b35d3488cc49ca93bb86e2519e5))

- **editor**: Reject theme names outside the themes folder and ask before replacing
  ([`a724fee`](https://github.com/bec-project/bec_qthemes/commit/a724feec62b92389ba7df876671d8d10d5a8ee33))

- **editor**: Tie the file watcher to the editor lifetime
  ([`a79a1da`](https://github.com/bec-project/bec_qthemes/commit/a79a1da420d0c158e057cc6aebdc17e99a62ce9b))

- **filter**: Return an empty url for a bad rotate argument
  ([`36f3ad6`](https://github.com/bec-project/bec_qthemes/commit/36f3ad64989fd37fa3608c0c576a8037b2b8349c))

- **palette**: Keep link text readable on fields
  ([`15cec3c`](https://github.com/bec-project/bec_qthemes/commit/15cec3ca37f228b40162abfa94632f77388e44b6))

- **palette**: Keep placeholder text readable
  ([`22a341f`](https://github.com/bec-project/bec_qthemes/commit/22a341fb9da30404a059153a86f0c0731b1053e5))

- **palette**: Set the accent role
  ([`ad1d569`](https://github.com/bec-project/bec_qthemes/commit/ad1d569070ac05a486ef2b512c7a320cfd7b92b2))

- **plots**: Restyle plain PlotWidgets on theme switches
  ([`97f00ff`](https://github.com/bec-project/bec_qthemes/commit/97f00ffd3c4436a0b2a0abf8162aa4973900e629))

- **stylesheet**: Keep tool button padding out of buttons inside line edits
  ([`d19b55a`](https://github.com/bec-project/bec_qthemes/commit/d19b55a1639685768f09787a0e5e965fd64366c2))

- **stylesheet**: Replace the grey default bars between docks
  ([`fec574c`](https://github.com/bec-project/bec_qthemes/commit/fec574c10dfa254bff0bc4a90bd8b0712330f6aa))

- **stylesheet**: Show disabled default buttons as disabled
  ([`b26e796`](https://github.com/bec-project/bec_qthemes/commit/b26e7961053dd24aa1cd911211cfb2d560d02a38))

- **stylesheet**: Show disabled editable combo boxes and read-only fields as disabled
  ([`487571d`](https://github.com/bec-project/bec_qthemes/commit/487571dd561a7430c18190610f4314b5e57b2719))

- **stylesheet**: Show the focus ring on read-only fields
  ([`54c887f`](https://github.com/bec-project/bec_qthemes/commit/54c887f555227dc7257da5db73a6270668cc47c2))

- **stylesheet**: Stop clipping tool box tabs
  ([`9661c09`](https://github.com/bec-project/bec_qthemes/commit/9661c098e38903c8ad144c4382c7ed238df87452))

- **theme**: Accept a path string in apply_theme
  ([`062c682`](https://github.com/bec-project/bec_qthemes/commit/062c682ba245fd20de5598459a1801d87a8159e9))

- **theme**: Hand out copies of theme colors
  ([`6a9fb7c`](https://github.com/bec-project/bec_qthemes/commit/6a9fb7cccbe7d36cec036d010579e9ad5d7a1823))

- **theme**: Leave the running theme intact when rendering fails
  ([`64dba68`](https://github.com/bec-project/bec_qthemes/commit/64dba6808f351902eddfc22a4c04fb376e5fbe08))

- **themes**: Make warning and emergency text readable on every surface
  ([`ccb52ac`](https://github.com/bec-project/bec_qthemes/commit/ccb52ac6f036994bc1c61000bef4bbe811b38722))

### Build System

- Align dev tool pins with bec_widgets
  ([`4eb1577`](https://github.com/bec-project/bec_qthemes/commit/4eb157747e7f46419b61d6f3d9ee207c12b75a39))

- License under BSD-3-Clause and keep the PyQtDarkTheme notice
  ([`3891208`](https://github.com/bec-project/bec_qthemes/commit/38912088757c3a3f0883176ea2e763ff27747a1f))

- Replace black and isort with ruff
  ([`131112b`](https://github.com/bec-project/bec_qthemes/commit/131112b01ba3a76361206271da732d834fb268b4))

### Continuous Integration

- Replace the unused GitLab pipeline with GitHub tests
  ([`6da7926`](https://github.com/bec-project/bec_qthemes/commit/6da7926af9351068c3e292e2b9b3a3f5e7e3a1d3))

### Documentation

- Describe the design model and effects, update requirements
  ([`48cbd9c`](https://github.com/bec-project/bec_qthemes/commit/48cbd9cefdc6c01f5913632505e2f08f69661ed2))

### Features

- **effects**: Add opt-in animation, hover glow and elevation helpers
  ([`dad4d75`](https://github.com/bec-project/bec_qthemes/commit/dad4d75d61f84880f6f4293c2b70b65f3d6493c2))

- **icons**: Add theme_icon that follows the theme colors
  ([`4e40d26`](https://github.com/bec-project/bec_qthemes/commit/4e40d26ab507a37a50f24e78bac44ff451337c69))

- **stylesheet**: Draw toolbars flat with a hairline
  ([`02d5231`](https://github.com/bec-project/bec_qthemes/commit/02d5231da9e67da5f4d94bbf26a749f8d238efeb))

- **stylesheet**: Modernize hover, pressed, focus and disabled states
  ([`0dd82b9`](https://github.com/bec-project/bec_qthemes/commit/0dd82b98d1bdac833e781bbf454191cca1d6a7ad))

- **stylesheet**: Rewrite theme_base.qss with full widget coverage and derived tokens
  ([`39596c5`](https://github.com/bec-project/bec_qthemes/commit/39596c5875b9c4d7a7a6e6af7375a27fbf9498f1))

- **theme**: Add color and sharp icon helpers for widgets that paint themselves
  ([`819b33a`](https://github.com/bec-project/bec_qthemes/commit/819b33a63218353d8dd33d04e7eca9f6e6e20912))

- **themes**: Give plots a soft inset panel inside cards
  ([`cc97871`](https://github.com/bec-project/bec_qthemes/commit/cc978718acb941f655413d6fabce5117992adba4))

- **themes**: Grid variant for trees whose editors fill their cells
  ([`4fb69fe`](https://github.com/bec-project/bec_qthemes/commit/4fb69fe86a01a065ef264f80d33807a5dac0edf0))

- **themes**: Light up dock splitters with an accent line on hover and drag
  ([`aa26f4a`](https://github.com/bec-project/bec_qthemes/commit/aa26f4aad9309fe29ebaeabd1bfcffd314cac2ba))

- **themes**: Soft cards dock look with a light mode rework
  ([`05f5bfc`](https://github.com/bec-project/bec_qthemes/commit/05f5bfc5b9cf51605f4cc497597ec665f714e352))

- **themes**: Tinted panels for group boxes, foldable ones included
  ([`887576e`](https://github.com/bec-project/bec_qthemes/commit/887576e95ba7f2f2fe6fb8159380c30c12c7f65f))

- **themes**: Tree and table headers as a band inside the rounded edge, rows tinted across
  ([`78d267e`](https://github.com/bec-project/bec_qthemes/commit/78d267ec8a24022d89a3a02d34fdb68e6cfc8435))

### Performance Improvements

- **cache**: Look up the package version once
  ([`52c055b`](https://github.com/bec-project/bec_qthemes/commit/52c055b7d1b76ae2b62b278b2fbcee1a634e0752))

### Refactoring

- Remove dead themes and tests and move theme data into the package
  ([`3ef8589`](https://github.com/bec-project/bec_qthemes/commit/3ef85896949a934745cc7e68a2357c2a9ca12bd2))

- Split theming core from editor tool
  ([`7db0744`](https://github.com/bec-project/bec_qthemes/commit/7db07446d89c5f72b10fc416c5c3ce1272c8fb5a))


## v1.4.0 (2026-12-11)

### Features

- Use bec_material_icons for material icons
  ([`ae07a54`](https://github.com/bec-project/bec_qthemes/commit/ae07a5436d2fef463987c767d6faeb5a4a650f66))


## v1.3.7 (2026-10-06)

### Bug Fixes

- **icons**: Hand cloned icon engines over to Qt
  ([`af58bf9`](https://github.com/bec-project/bec_qthemes/commit/af58bf9c1bc3bcea0b712280acffd42a5fd63909))

- **icons**: Keep Python icon engines out of cyclic garbage
  ([`47fadda`](https://github.com/bec-project/bec_qthemes/commit/47faddaf32e8bd0571f47492b6421dbcc0ac8200))


## v1.3.6 (2026-10-02)

### Bug Fixes

- **deps**: Allow bec_lib v4
  ([`6d478ea`](https://github.com/bec-project/bec_qthemes/commit/6d478eacdad881558d11e702587ba151eb5eedce))


## v1.3.5 (2026-07-14)

### Bug Fixes

- **stylesheet**: Corrected LineEdits and TreeWidget cells
  ([`ff7cd08`](https://github.com/bec-project/bec_qthemes/commit/ff7cd08ea325b2610379379a95bd619a50624288))


## v1.3.4 (2026-03-11)

### Bug Fixes

- **cache**: Cache folder location fetched from ServiceConfig
  ([`02cc92f`](https://github.com/bec-project/bec_qthemes/commit/02cc92f25663a2c6ba4b31360c5acf172b3a9019))

### Build System

- Added bec_lib
  ([`14a3ff9`](https://github.com/bec-project/bec_qthemes/commit/14a3ff92dbf0fa841d8df56021d2dda4cb188e4e))


## v1.3.3 (2025-11-27)

### Bug Fixes

- **QTreeView**: Remove indentation from css file as this is no valid property
  ([`e8c5e8e`](https://github.com/bec-project/bec_qthemes/commit/e8c5e8efd6de7128d65bed344f9f8126c7b674f2))


## v1.3.2 (2025-11-27)

### Bug Fixes

- **qss**: New variant for QPushButton "title"
  ([`ab75ef8`](https://github.com/bec-project/bec_qthemes/commit/ab75ef8c7094af6046cb5c96961eb006c2e323c9))


## v1.3.1 (2025-11-23)

### Bug Fixes

- **material_icon**: Specify type hints for convert_to_pixmap parameter
  ([`58b0cdd`](https://github.com/bec-project/bec_qthemes/commit/58b0cdd896cfa2432c8fe6da708e31e4153655ff))


## v1.3.0 (2025-11-18)

### Bug Fixes

- Duplicate theme_base.qss removed
  ([`ce81f1a`](https://github.com/bec-project/bec_qthemes/commit/ce81f1af1ad0507e6a309ad59f57ce58a677a3c4))

- Imports optimised
  ([`06dba6e`](https://github.com/bec-project/bec_qthemes/commit/06dba6edbe53fbfe46b3b89a6c43874b237c048b))

- **qss_editor**: Minor palette optimization
  ([`b434e35`](https://github.com/bec-project/bec_qthemes/commit/b434e35e228d15582b1e203a423dfd499a4802fe))

- **theme_base**: Removed border and background from disabled QToolButton
  ([`45a64ca`](https://github.com/bec-project/bec_qthemes/commit/45a64ca8e49f584e8e225f1c6b8296f8dac257a8))

- **theme_base**: Removed default alternating rows
  ([`b69f33f`](https://github.com/bec-project/bec_qthemes/commit/b69f33f11e6495aa5f992a79e7331a1a7227e37f))

### Features

- **ads**: Cards and compact variant styling
  ([`95a5628`](https://github.com/bec-project/bec_qthemes/commit/95a5628b50a24f0f8e3778e90e68624c1a8c5e4c))


## v1.2.2 (2025-10-03)

### Bug Fixes

- **theme_base**: Padding removed from the table items
  ([`aa61d0c`](https://github.com/bec-project/bec_qthemes/commit/aa61d0c9e36f6a6a5b29327b3ea334588f7d1d08))


## v1.2.1 (2025-09-11)

### Bug Fixes

- **theme**: Accent colors defaults added if not provided
  ([`773c1b5`](https://github.com/bec-project/bec_qthemes/commit/773c1b54114990e998357900ce47d9d6de28e32f))


## v1.2.0 (2025-09-11)

### Features

- **qss**: Adjusted native and bec specific main app component
  ([`1591f68`](https://github.com/bec-project/bec_qthemes/commit/1591f68afa11ffc30249ae67248e2d48a1fd6bb1))


## v1.1.2 (2025-08-28)

### Bug Fixes

- **theme**: Prevent reapplying the same theme if already set
  ([`bc9ddcf`](https://github.com/bec-project/bec_qthemes/commit/bc9ddcfdee9e6f88cb9ff1445f93b85dab36e44a))


## v1.1.1 (2025-08-26)

### Bug Fixes

- **update**: Fix bug that prevented widgets from receiving theme updates
  ([`2e7117d`](https://github.com/bec-project/bec_qthemes/commit/2e7117d3468700f953fb9471e77e17dd7bda0ae8))


## v1.1.0 (2025-08-25)

### Bug Fixes

- Vim icon added
  ([`d9cfce4`](https://github.com/bec-project/bec_qthemes/commit/d9cfce45e3dda98a9d9d9417d1a9c2306d7f0cd8))

- **qss**: Styling review
  ([`cfbca4f`](https://github.com/bec-project/bec_qthemes/commit/cfbca4fc079f4f804e08829ea1d43b6f1993a863))

### Features

- **pyqtgraph**: Pyqtgraph options added to qss
  ([`69b0204`](https://github.com/bec-project/bec_qthemes/commit/69b0204ae532613c1cb85e70928399b6a193884a))


## v1.0.0 (2025-08-22)

### Features

- **bec_qthemes**: Whole repo rewritten
  ([`341cd47`](https://github.com/bec-project/bec_qthemes/commit/341cd4729d9f22f144826f456df740f7633c87c4))


## v0.7.1 (2025-08-22)

### Bug Fixes

- **accent colors**: Set default accent colors for light and dark themes
  ([`3a47101`](https://github.com/bec-project/bec_qthemes/commit/3a47101e4468bb4d5b12a9c730b661e2885180b8))

### Continuous Integration

- Add semantic_release job
  ([`cc7a7e9`](https://github.com/bec-project/bec_qthemes/commit/cc7a7e962e3038d2fcf40cf1d080e9cd74626593))

- Fix release vars for github
  ([`fdfe252`](https://github.com/bec-project/bec_qthemes/commit/fdfe252fe11c5bc870bd0f4deb478c9f5a20a7c9))

### Documentation

- Add logo
  ([`862cf5c`](https://github.com/bec-project/bec_qthemes/commit/862cf5c9283923b023b3b2f10e4d999f21816d67))


## v0.7.0 (2024-09-05)

### Bug Fixes

- **theme**: Fixed theme container for linux
  ([`48dc8e6`](https://github.com/bec-project/bec_qthemes/commit/48dc8e6a397d312900c07721eda7052cf3b9fc32))

### Features

- **accent colors**: Added custom accent colors and transitioned to themecontainer
  ([`7a203f8`](https://github.com/bec-project/bec_qthemes/commit/7a203f8cff8993e9f99c1bed292658f685833b0f))


## v0.6.0 (2024-08-31)

### Features

- **event filter**: Added option to disable the event filter
  ([`6afb9d3`](https://github.com/bec-project/bec_qthemes/commit/6afb9d3954775c25bd612b19096f4508c10fba23))


## v0.5.1 (2024-08-31)

### Bug Fixes

- **theme_signal**: Do not recreate theme signal instance on repeated calls
  ([`9a4afda`](https://github.com/bec-project/bec_qthemes/commit/9a4afdac4459414b7bc635bc80c5a3214f1eb2e1))


## v0.5.0 (2024-08-30)

### Features

- Added theme signal to qapp
  ([`bb71cba`](https://github.com/bec-project/bec_qthemes/commit/bb71cba8e17ca8d5b7b91d4f6115c3e618c63237))


## v0.4.3 (2024-08-28)

### Bug Fixes

- Fixed self.color typo
  ([`5c93b01`](https://github.com/bec-project/bec_qthemes/commit/5c93b01f2e3dc9418901f12ddd9b9008a8e24dd6))


## v0.4.2 (2024-08-23)

### Bug Fixes

- Fixed icon update
  ([`a5918a3`](https://github.com/bec-project/bec_qthemes/commit/a5918a3a0d4927ed43529e427d1300ce76a6ee33))


## v0.4.1 (2024-08-23)

### Bug Fixes

- Theme fallback
  ([`640911a`](https://github.com/bec-project/bec_qthemes/commit/640911a4afc07020c666b06ebd5322ba58328757))


## v0.4.0 (2024-08-23)

### Bug Fixes

- Use currently selected theme for icons
  ([`2a0c73e`](https://github.com/bec-project/bec_qthemes/commit/2a0c73ec5fcb5fb6ea97fe31ab719f3687f26f95))

### Features

- Store theme and theme mode in qapp
  ([`6761281`](https://github.com/bec-project/bec_qthemes/commit/67612811ba077ae823a6c4f7d84b0f2edafdf760))


## v0.3.0 (2024-08-23)

### Features

- Added fft and log_scale icons; removed duplicates
  ([`35a4a8d`](https://github.com/bec-project/bec_qthemes/commit/35a4a8db39f96340e306701a352836e3639038af))

- Added support for stoke color replacement
  ([`d26db16`](https://github.com/bec-project/bec_qthemes/commit/d26db16d3596484f497da0869add12ebf2945606))

- Fall back to non-filled icons if filled icons are not found
  ([`1705a9d`](https://github.com/bec-project/bec_qthemes/commit/1705a9df0984b7f545f0dc36dfcfcce9e24305cc))


## v0.2.1 (2024-08-23)

### Bug Fixes

- Fixed render update for custom icons
  ([`72190c4`](https://github.com/bec-project/bec_qthemes/commit/72190c45884ecda5dc9c5ef109d8730f286f8f0e))


## v0.2.0 (2024-08-21)

### Features

- Added option to create filled icons
  ([`538893d`](https://github.com/bec-project/bec_qthemes/commit/538893d898825a18f01d47c705d3c2869016d892))


## v0.1.1 (2024-08-21)

### Bug Fixes

- Fixed material icon width
  ([`da2381d`](https://github.com/bec-project/bec_qthemes/commit/da2381d8abaa40e7aedf2f9b9c2d94b6a1625ab7))


## v0.1.0 (2024-08-21)

### Build System

- Import material icons by default
  ([`d1dcbfd`](https://github.com/bec-project/bec_qthemes/commit/d1dcbfdd48fc4f67d69d17cf12f6e084df26cf90))

### Features

- Added material_icons engine
  ([`3a1a37e`](https://github.com/bec-project/bec_qthemes/commit/3a1a37e241a7f32e0ab209c7ce2ffc18160ed9f6))


## v0.0.2 (2024-07-22)

### Bug Fixes

- Removed webengine deps
  ([`2b887ff`](https://github.com/bec-project/bec_qthemes/commit/2b887ffabc6932ffc3b8518ba065223f828c2f88))


## v0.0.1 (2024-07-22)

### Bug Fixes

- Fixed darkdetect dependency
  ([`93d3561`](https://github.com/bec-project/bec_qthemes/commit/93d35616b6fc4198edc9c5de57e8c7272ecac454))

### Continuous Integration

- Fixed install of qt deps
  ([`ae1eae3`](https://github.com/bec-project/bec_qthemes/commit/ae1eae360cf23e95d81e91fb54b73ca659291d33))

- Fixed test job name
  ([`c1f83d2`](https://github.com/bec-project/bec_qthemes/commit/c1f83d242e585e6be1aef7fdaf660fd3bb2fc38e))

- Fixed test stage and removed outdated jobs
  ([`a33e36d`](https://github.com/bec-project/bec_qthemes/commit/a33e36d660501a4ac785762839872f19d44bd756))
