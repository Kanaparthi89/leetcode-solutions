class Solution {
public:
    vector<vector<int>> findFarmland(vector<vector<int>>& land) {
        int m = land.size();
        int n = land[0].size();

        vector<vector<int>> ans;

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (land[i][j] == 0)
                    continue;

                // Skip cells that are not top-left corners
                if (i > 0 && land[i - 1][j] == 1)
                    continue;

                if (j > 0 && land[i][j - 1] == 1)
                    continue;

                int r = i;
                int c = j;

                // Find the bottom boundary
                while (r + 1 < m && land[r + 1][j] == 1)
                    r++;

                // Find the right boundary
                while (c + 1 < n && land[i][c + 1] == 1)
                    c++;

                ans.push_back({i, j, r, c});
            }
        }

        return ans;
    }
};
