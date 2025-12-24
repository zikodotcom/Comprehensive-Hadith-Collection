"""
Debug the text to see what characters are there
"""
import sys
import io

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = "فَسَأَلَهُ عَنْ وَقْتِ صَلَاةِ الصُّبْحِ"

print("Text:", text)
print("\nCharacter breakdown:")
for i, char in enumerate(text):
    print(f"{i:3d}: '{char}' U+{ord(char):04X} {repr(char)}")

