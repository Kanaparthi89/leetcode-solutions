
class Solution {
public:
    long long getLCM(long long a, long long b) {
        return (a / gcd(a, b)) * b;
    }

    int nthUglyNumber(int n, int a, int b, int c) {
        long long ab = getLCM(a, b);
        long long bc = getLCM(b, c);
        long long ac = getLCM(a, c);
        long long abc = getLCM(ab, c);

        long long left = 1, right = 2000000000;

        while (left < right) {
            long long mid = left + (right - left) / 2;

            long long count = mid / a + mid / b + mid / c
                            - mid / ab - mid / bc - mid / ac
                            + mid / abc;

            if (count >= n) {
                right = mid;
            } else {
                left = mid + 1;
            }
        }

        return left;
    }
};
