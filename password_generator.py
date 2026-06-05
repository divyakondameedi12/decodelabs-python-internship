# ============================================================
#   DecodeLabs — Python Internship | Batch 2026
#   Project 3  :  Enterprise Random Password Generator
#   Key Skills :  import random, import string, import secrets
#                 String manipulation, ''.join(), entropy math
#                 Library Integration, NIST 2024 guidelines
#   Author     :  Junior Python Developer @ DecodeLabs
# ============================================================

# ── Standard Library Imports (No pip needed!) ─────────────────
import string    # string.ascii_letters, string.digits, string.punctuation
import secrets   # secrets.choice() — cryptographically secure (enterprise standard)
import math      # math.log2() — for entropy calculation E = L × log2(R)
import json      # JSON serialization — RAM → Disk persistence
import os        # File system operations
from datetime import datetime

# ── IMPORTANT: Why secrets over random? ───────────────────────
# random module  → Mersenne Twister → seeded by system time → PREDICTABLE
# secrets module → OS hardware-level entropy noise          → UNPREDICTABLE
# For passwords, always use secrets. Never use random.

# ── Character Pool Constants (string module) ──────────────────
# Professional engineers use string module — NOT manually typed arrays
# Manually typing "abcdefg..." is tedious, error-prone, and amateur.

LOWERCASE  = string.ascii_lowercase    # 'abcdefghijklmnopqrstuvwxyz'
UPPERCASE  = string.ascii_uppercase    # 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
DIGITS     = string.digits             # '0123456789'
SYMBOLS    = string.punctuation        # '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'

# ── NIST SP 800-63-4 (2024) Validated Constants ───────────────
MIN_LENGTH       = 8     # Absolute minimum (warn if below 15)
RECOMMENDED_MIN  = 15    # NIST 2024: minimum for high-security contexts
MAX_LENGTH       = 64    # NIST 2024: systems must support up to 64 characters
DATA_FILE        = "password_history.json"


# ── Persistence Helpers ───────────────────────────────────────

def load_history():
    """Load saved password records from disk."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_history(history):
    """Serialize password history from RAM → Disk."""
    with open(DATA_FILE, "w") as f:
        json.dump(history, f, indent=4)


# ── Phase 1: INPUT — Environmental Requirements & Validation ──

def get_password_length():
    """
    Validate user input for password length.
    The input phase is the first point of failure in any system.
    Must capture a target INTEGER — rigorous validation required.
    """
    while True:
        try:
            length = int(input("  📏  Enter password length (8–64) : "))
            if length < MIN_LENGTH:
                print(f"  ⚠️   Minimum length is {MIN_LENGTH}. Try again.")
            elif length > MAX_LENGTH:
                print(f"  ⚠️   Maximum length is {MAX_LENGTH} (NIST 2024). Try again.")
            else:
                # NIST 2024 advisory warning
                if length < RECOMMENDED_MIN:
                    print(f"  ⚠️   NIST 2024 recommends minimum {RECOMMENDED_MIN} chars")
                    print(       "       for high-security contexts. Proceeding anyway.")
                return length
        except ValueError:
            print("  ⚠️   Please enter a valid whole number.")

def get_character_options():
    """Let user choose which character pools to include."""
    print("\n  🔧  Customize your password character set:")
    print("  (Press Enter to accept defaults — all enabled)")

    def ask(prompt, default=True):
        choice = input(f"  {prompt} [Y/n] : ").strip().lower()
        return choice != 'n'

    use_upper   = ask("Include UPPERCASE letters? (A-Z)      ")
    use_lower   = ask("Include lowercase letters? (a-z)      ")
    use_digits  = ask("Include DIGITS?            (0-9)      ")
    use_symbols = ask("Include SYMBOLS?           (!@#$...)  ")

    if not any([use_upper, use_lower, use_digits, use_symbols]):
        print("  ⚠️   At least one character type required. Enabling all.")
        return True, True, True, True

    return use_upper, use_lower, use_digits, use_symbols

def get_quantity():
    """How many passwords to generate in this batch."""
    while True:
        try:
            n = int(input("  🔢  How many passwords to generate? (1–10) : "))
            if 1 <= n <= 10:
                return n
            print("  ⚠️   Enter a number between 1 and 10.")
        except ValueError:
            print("  ⚠️   Please enter a valid number.")


# ── Phase 2: PROCESS — The Backend Transformation Engine ──────

def build_character_pool(use_upper, use_lower, use_digits, use_symbols):
    """
    Pool the character sets selected by the user.
    Professional engineers use the string module — NOT manual arrays.
    """
    pool = ""
    guaranteed = []   # Guarantee at least one char from each selected type

    if use_upper:
        pool += UPPERCASE
        guaranteed.append(secrets.choice(UPPERCASE))   # Guarantee 1 uppercase

    if use_lower:
        pool += LOWERCASE
        guaranteed.append(secrets.choice(LOWERCASE))   # Guarantee 1 lowercase

    if use_digits:
        pool += DIGITS
        guaranteed.append(secrets.choice(DIGITS))      # Guarantee 1 digit

    if use_symbols:
        pool += SYMBOLS
        guaranteed.append(secrets.choice(SYMBOLS))     # Guarantee 1 symbol

    return pool, guaranteed

def generate_password(length, pool, guaranteed):
    """
    THE CORE ENGINE — Phase 2: Computational Transformation.

    Enterprise approach: ''.join() — O(N) linear time complexity
    Junior approach:     password += char — O(N²) quadratic (AVOID!)

    Why? Strings are IMMUTABLE in Python.
    Every += creates a brand new string object in memory (copy + discard).
    ''.join() calculates total size ONCE → single memory allocation → O(N).

    Uses secrets.choice() — NOT random.choice():
    secrets → OS hardware-level entropy → truly unpredictable
    random  → Mersenne Twister (seeded by time) → predictable by attacker
    """
    # Fill remaining characters from pool using secrets (cryptographically secure)
    remaining_length = length - len(guaranteed)
    remaining_chars  = [secrets.choice(pool) for _ in range(remaining_length)]

    # Combine guaranteed + remaining characters
    all_chars = guaranteed + remaining_chars

    # SHUFFLE using secrets to remove predictable position of guaranteed chars
    # secrets.SystemRandom() uses OS entropy for shuffling too
    secrets.SystemRandom().shuffle(all_chars)

    # Enterprise approach: ''.join() — O(N) — single memory allocation
    password = ''.join(all_chars)

    return password


# ── Phase 3: OUTPUT — Mathematical Provision of Security ──────

def calculate_entropy(length, pool_size):
    """
    Information Entropy Formula (Shannon):
        E = L × log2(R)
    where:
        E = entropy in bits (measures unpredictability)
        L = length of the password
        R = size of the character pool (e.g., 62 for alphanumeric)

    Higher entropy = harder to crack.
    8  chars (pool=62):  E ≈ 47.6 bits  → cracked in ~2 days by GPU
    16 chars (pool=94):  E ≈ 104.9 bits → secure for millions of years
    """
    if pool_size <= 1:
        return 0
    entropy = length * math.log2(pool_size)
    return round(entropy, 2)

def get_strength_label(entropy):
    """Map entropy bits to human-readable strength rating."""
    if   entropy < 28:  return "❌  VERY WEAK   — Do not use"
    elif entropy < 36:  return "🟠  WEAK        — Risky"
    elif entropy < 60:  return "🟡  MODERATE    — Acceptable for low-risk"
    elif entropy < 80:  return "🟢  STRONG      — Good for most uses"
    elif entropy < 100: return "💪  VERY STRONG — Excellent"
    else:               return "🔒  UNBREAKABLE — Enterprise grade"

def get_crack_time(entropy):
    """Estimate crack time assuming 10 billion guesses/second (modern GPU)."""
    guesses_per_sec = 10_000_000_000   # 10 billion
    combinations    = 2 ** entropy
    seconds         = combinations / guesses_per_sec

    if   seconds < 60:           return f"{seconds:.1f} seconds"
    elif seconds < 3600:         return f"{seconds/60:.1f} minutes"
    elif seconds < 86400:        return f"{seconds/3600:.1f} hours"
    elif seconds < 31536000:     return f"{seconds/86400:.1f} days"
    elif seconds < 3.15e10:      return f"{seconds/31536000:.1f} years"
    else:                        return "Millions of years 🔒"

def display_password_report(password, pool_size, index=1):
    """Display generated password with full security analysis."""
    length  = len(password)
    entropy = calculate_entropy(length, pool_size)
    label   = get_strength_label(entropy)
    crack   = get_crack_time(entropy)

    print(f"\n  {'─'*47}")
    print(f"  🔑  Password #{index}")
    print(f"  {'─'*47}")
    print(f"  {password}")
    print(f"  {'─'*47}")
    print(f"  📏  Length       :  {length} characters")
    print(f"  🎯  Pool Size    :  {pool_size} characters")
    print(f"  📊  Entropy      :  {entropy} bits  [E = L × log₂(R)]")
    print(f"  🛡️   Strength     :  {label}")
    print(f"  ⏱️   Crack Time   :  {crack}  (at 10B guesses/sec)")


# ── History Management ────────────────────────────────────────

def view_history(history):
    """Display saved password generation history."""
    print("\n" + "═" * 52)
    print("   📜  PASSWORD GENERATION HISTORY")
    print("═" * 52)

    if not history:
        print("  No history found.")
        print("═" * 52)
        return

    for record in history[-10:]:   # Show last 10 records
        print(f"  [{record['date']}]  Length: {record['length']}"
              f"  |  Entropy: {record['entropy']} bits"
              f"  |  Strength: {record['strength']}")
    print("═" * 52)


# ── Main Menu ─────────────────────────────────────────────────

def show_menu():
    print("\n" + "═" * 52)
    print("    🔐  DecodeLabs — Password Generator")
    print("         Enterprise Security Edition")
    print("═" * 52)
    print("    1.  🔑  Generate Password(s)")
    print("    2.  📜  View History")
    print("    3.  🚪  Exit")
    print("─" * 52)

def generate_flow(history):
    """Full IPO flow for password generation."""
    print("\n" + "─" * 52)
    print("  ⚙️   CONFIGURE YOUR PASSWORD")
    print("─" * 52)

    # ── PHASE 1: INPUT — Environmental requirements ────────────
    length                                  = get_password_length()
    use_upper, use_lower, use_digits, use_symbols = get_character_options()
    quantity                                = get_quantity()

    # ── PHASE 2: PROCESS — Build pool & generate ──────────────
    pool, guaranteed = build_character_pool(
        use_upper, use_lower, use_digits, use_symbols
    )
    pool_size = len(set(pool))   # Unique chars in pool = R in E = L × log2(R)

    print("\n" + "═" * 52)
    print(f"  🚀  Generating {quantity} password(s)...")
    print("═" * 52)

    generated = []
    for i in range(1, quantity + 1):
        password = generate_password(length, pool, guaranteed[:])
        entropy  = calculate_entropy(length, pool_size)

        # ── PHASE 3: OUTPUT — Display security report ──────────
        display_password_report(password, pool_size, index=i)
        generated.append(password)

        # Save to history
        history.append({
            "date"    : datetime.now().strftime("%Y-%m-%d %H:%M"),
            "length"  : length,
            "entropy" : calculate_entropy(length, pool_size),
            "strength": get_strength_label(entropy).split("—")[0].strip(),
            "pool"    : pool_size
        })

    save_history(history)

    # Copy reminder
    print("\n  ✅  Done! Copy your password(s) from above.")
    print("  🔒  Tip: Never store plain-text passwords.")
    print("       Use a password manager like Bitwarden.")


def main():
    """
    Entry point — The Gatekeeper.
    if __name__ == '__main__': main()
    """
    print("\n  Welcome to DecodeLabs Password Generator! 🔐")
    print("  Powered by: secrets + string + NIST 2024 guidelines\n")

    history = load_history()

    while True:
        show_menu()
        choice = input("    Choose an option (1-3) : ").strip()

        if choice == "1":
            generate_flow(history)
        elif choice == "2":
            view_history(history)
        elif choice == "3":
            print("\n  👋  Stay secure. — DecodeLabs\n")
            break
        else:
            print("\n  ⚠️   Invalid choice. Enter 1, 2, or 3.")


# ── Gatekeeper Guard ──────────────────────────────────────────
if __name__ == "__main__":
    main()
