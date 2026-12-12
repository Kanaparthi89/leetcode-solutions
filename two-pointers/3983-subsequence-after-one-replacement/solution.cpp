class Solution {
public:
    bool canMakeSubsequence(string s, string t) {
        int n = s.size(), m = t.size();

        if (n > m) return false;

        int exact = 0, changed = 0;

        for (char c : t) {
            if (changed < n) {
                if (s[changed] == c)
                    changed++;

                changed = max(changed, exact + 1);
            }

            if (exact < n && s[exact] == c)
                exact++;

            if (changed == n)
                return true;
        }

        return false;
    }
};
