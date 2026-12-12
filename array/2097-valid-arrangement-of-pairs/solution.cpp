class Solution {
public:
    vector<vector<int>> validArrangement(vector<vector<int>>& pairs) {
        unordered_map<int, vector<int>> adj;
        unordered_map<int, int> degree;

        for (auto& p : pairs) {
            adj[p[0]].push_back(p[1]);
            degree[p[0]]++;
            degree[p[1]]--;
        }

        int start = pairs[0][0];

        // Find the starting node of the Eulerian path
        for (auto& [node, d] : degree) {
            if (d == 1) {
                start = node;
                break;
            }
        }

        vector<int> path;
        stack<int> st;
        st.push(start);

        // Hierholzer's Algorithm
        while (!st.empty()) {
            int node = st.top();

            if (!adj[node].empty()) {
                int next = adj[node].back();
                adj[node].pop_back();
                st.push(next);
            } else {
                path.push_back(node);
                st.pop();
            }
        }

        reverse(path.begin(), path.end());

        vector<vector<int>> result;

        for (int i = 1; i < path.size(); i++) {
            result.push_back({path[i - 1], path[i]});
        }

        return result;
    }
};
