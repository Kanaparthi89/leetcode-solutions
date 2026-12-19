class Solution {
public:
    bool isPrefixString(string s, vector<string>& words) {
        string temp = "";

        for (const string& word : words) {
            temp += word;

            if (temp == s)
                return true;

            if (temp.length() >= s.length())
                return false;
        }

        return false;
    }
};
