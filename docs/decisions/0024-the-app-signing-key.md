# Where the app's signing key is kept

*31 December 2026.*

**Problem:** Android installs a new version over the old one only if both are signed with the same key (APP-1). The repositories are public, so the key and its password must stay out of Git.

**Options:**
- **Android Studio's "Generate Signed APK".** Nothing to set up, but the file and password are chosen by hand for each release, and `installRelease` cannot use the key.
- **A settings file in the repository folder,** ignored by Git. One wrong change to `.gitignore` would publish the password.
- **Gradle properties in the user folder,** where the server's address already is. Outside every repository, and every build finds them.
- **A key in the pipeline,** to build releases on GitHub. It would put the key in another place, and the APK would hold the server's address in a public run.

**Decision:** Gradle properties in the user folder. The key is a PKCS12 file with one RSA key of 4096 bits, the alias `spendcairn`, and 10,000 days of validity. The owner creates it, and keeps two backups of the file and its password in two places.

**What follows:**
- Releases are built on the owner's PC.
- The password is in plain text in the user folder, so whoever can read the owner's Windows account can sign an update.
- A build without the two properties, as in CI, makes an unsigned APK, which no phone installs.
- If the key and both backups are lost, everyone must uninstall the app and install a new one. Their data is on the server and stays.
