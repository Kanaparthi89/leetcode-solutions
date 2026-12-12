
class Solution {
public:
    int maximumSaleItems(vector<vector<int>>& items, int budget) {
        int n = items.size();

        vector<int> freq(n + 1, 0);
        vector<int> cnt(n + 1, 0);

        long long cheapest = LLONG_MAX;
        long long money = budget;
        long long ans = 0;

        for (auto& item : items) {
            freq[item[0]]++;
            cheapest = min(cheapest, (long long)item[1]);
        }

        for (int i = 1; i <= n; i++) {
            for (int j = i; j <= n; j += i) {
                cnt[i] += freq[j];
            }
        }

        sort(items.begin(), items.end(),
            [](const vector<int>& a, const vector<int>& b) {
                return a[1] < b[1];
            });

        for (auto& item : items) {
            int factor = item[0];
            long long price = item[1];

            if (price >= 2LL * cheapest) {
                break;
            }

            long long limit = cnt[factor] - 1;
            long long take = min(limit, money / price);

            ans += 2LL * take;
            money -= take * price;
        }

        ans += money / cheapest;

        return (int)ans;
    }
};
