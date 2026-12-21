class Solution {
private:
    int dp[41][41][2001];

    bool dfs(string& s1, string& s2, int i, int j, int diff) {
        int n = s1.size();
        int m = s2.size();

        if (i == n && j == m)
            return diff == 0;

        int& ans = dp[i][j][diff + 1000];

        if (ans != -1)
            return ans;

        // Process numbers from s1
        if (i < n && isdigit(s1[i])) {
            int num = 0;

            for (int k = i; k < n && isdigit(s1[k]); k++) {
                num = num * 10 + (s1[k] - '0');

                if (dfs(s1, s2, k + 1, j, diff + num))
                    return ans = 1;
            }
        }

        // Process numbers from s2
        if (j < m && isdigit(s2[j])) {
            int num = 0;

            for (int k = j; k < m && isdigit(s2[k]); k++) {
                num = num * 10 + (s2[k] - '0');

                if (dfs(s1, s2, i, k + 1, diff - num))
                    return ans = 1;
            }
        }

        // Match an extra character from s1 with a letter in s2
        if (diff > 0 && j < m && isalpha(s2[j])) {
            if (dfs(s1, s2, i, j + 1, diff - 1))
                return ans = 1;
        }

        // Match an extra character from s2 with a letter in s1
        if (diff < 0 && i < n && isalpha(s1[i])) {
            if (dfs(s1, s2, i + 1, j, diff + 1))
                return ans = 1;
        }

        // Match two actual letters
        if (diff == 0 && i < n && j < m &&
            isalpha(s1[i]) && s1[i] == s2[j]) {
            if (dfs(s1, s2, i + 1, j + 1, 0))
                return ans = 1;
        }

        return ans = 0;
    }

public:
    bool possiblyEquals(string s1, string s2) {
        memset(dp, -1, sizeof(dp));
        return dfs(s1, s2, 0, 0, 0);
    }
};
