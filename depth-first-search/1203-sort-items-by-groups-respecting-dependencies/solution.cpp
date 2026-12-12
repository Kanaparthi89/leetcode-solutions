
class Solution {
public:
    vector<int> topologicalSort(vector<vector<int>>& graph,
                                vector<int>& indegree) {
        queue<int> q;
        vector<int> order;

        for (int i = 0; i < indegree.size(); i++) {
            if (indegree[i] == 0) {
                q.push(i);
            }
        }

        while (!q.empty()) {
            int node = q.front();
            q.pop();

            order.push_back(node);

            for (int next : graph[node]) {
                if (--indegree[next] == 0) {
                    q.push(next);
                }
            }
        }

        if (order.size() != graph.size()) {
            return {};
        }

        return order;
    }

    vector<int> sortItems(int n, int m, vector<int>& group,
                          vector<vector<int>>& beforeItems) {
        
        // Assign a unique group to every ungrouped item
        for (int i = 0; i < n; i++) {
            if (group[i] == -1) {
                group[i] = m++;
            }
        }

        vector<vector<int>> itemGraph(n);
        vector<vector<int>> groupGraph(m);

        vector<int> itemIndegree(n, 0);
        vector<int> groupIndegree(m, 0);

        // Build item and group dependency graphs
        for (int i = 0; i < n; i++) {
            for (int prev : beforeItems[i]) {
                itemGraph[prev].push_back(i);
                itemIndegree[i]++;

                if (group[prev] != group[i]) {
                    groupGraph[group[prev]].push_back(group[i]);
                    groupIndegree[group[i]]++;
                }
            }
        }

        // Topologically sort items and groups
        vector<int> itemOrder =
            topologicalSort(itemGraph, itemIndegree);

        vector<int> groupOrder =
            topologicalSort(groupGraph, groupIndegree);

        // Check for cycles
        if (itemOrder.empty() || groupOrder.empty()) {
            return {};
        }

        // Collect sorted items according to their groups
        vector<vector<int>> groupedItems(m);

        for (int item : itemOrder) {
            groupedItems[group[item]].push_back(item);
        }

        // Combine items according to sorted group order
        vector<int> result;

        for (int g : groupOrder) {
            for (int item : groupedItems[g]) {
                result.push_back(item);
            }
        }

        return result;
    }
};
