class Solution {
    public int maximumSaleItems(int[][] items, int budget) {
        int n = items.length;
        int[] dp = new int[budget + 1];

        for (int i = 0; i < n; i++) {
            int factor = items[i][0];
            int price = items[i][1];
            int free = 0;

            if (price > budget) {
                continue;
            }

            // Count free items obtained from purchasing item i
            for (int j = 0; j < n; j++) {
                if (i != j && items[j][0] % factor == 0) {
                    free++;
                }
            }

            // First purchase: 1 purchased copy + free copies
            for (int b = budget; b >= price; b--) {
                dp[b] = Math.max(dp[b],
                                 dp[b - price] + 1 + free);
            }

            // Additional purchases: only 1 copy each
            for (int b = price; b <= budget; b++) {
                dp[b] = Math.max(dp[b],
                                 dp[b - price] + 1);
            }
        }

        return dp[budget];
    }
}
