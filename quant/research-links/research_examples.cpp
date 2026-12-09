#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Values = std::vector<double>;

void require(bool condition) {
    if (!condition) throw std::invalid_argument("Invalid example input");
}

Values covariance(const Values& x) {
    require(x.size() == 4);
    const auto a = x[0], b = x[1], c = x[2], gamma = x[3];
    require(a >= 0 && b >= 0 && std::abs(c) <= std::sqrt(a) * std::sqrt(b));
    require(gamma >= 0 && gamma <= 1);
    const double scale = a + b;
    const double direction = (1 - gamma) * (scale - 2 * c) + gamma * scale;
    require(direction > 0);
    const double imbalance = (1 - gamma) * (b - a);
    return {0.5 + imbalance / (2 * direction), direction,
            (1 - gamma) * imbalance / (direction * direction)};
}

struct Group {
    double count = 0;
    double predicted = 0;
    double observed = 0;
};

Values brier(const Values& x) {
    require(!x.empty() && x.size() % 3 == 0);
    std::map<double, Group> groups;
    double total_outcomes = 0;
    double raw = 0;
    for (std::size_t i = 0; i < x.size(); i += 3) {
        const double p = x[i], y = x[i + 1];
        require(p >= 0 && p <= 1 && (y == 0 || y == 1));
        auto& group = groups[x[i + 2]];
        ++group.count;
        group.predicted += p;
        group.observed += y;
        total_outcomes += y;
        raw += (p - y) * (p - y);
    }
    const double n = x.size() / 3;
    const double rate = total_outcomes / n;
    const double uncertainty = rate * (1 - rate);
    double reliability = 0;
    double resolution = 0;
    for (const auto& entry : groups) {
        const auto& group = entry.second;
        const double prediction = group.predicted / group.count;
        const double outcome = group.observed / group.count;
        reliability += group.count / n * (prediction - outcome) * (prediction - outcome);
        resolution += group.count / n * (outcome - rate) * (outcome - rate);
    }
    double grouped = 0;
    for (std::size_t i = 0; i < x.size(); i += 3) {
        const auto& group = groups.at(x[i + 2]);
        const double residual = group.predicted / group.count - x[i + 1];
        grouped += residual * residual / n;
    }
    return {raw / n, grouped, uncertainty, resolution, reliability, raw / n - grouped};
}

Values butterfly(const Values& x) {
    require(x.size() == 9 && x[0] < x[1] && x[1] < x[2]);
    for (std::size_t i = 3; i < 6; ++i)
        require(x[i] >= 0 && x[i + 3] >= x[i]);
    const double left = 1 / (x[1] - x[0]), right = 1 / (x[2] - x[1]);
    const double middle = -(left + right);
    const double mid = (left * (x[3] + x[6]) + middle * (x[4] + x[7])
                        + right * (x[5] + x[8])) / 2;
    const double cost = left * x[6] + middle * x[4] + right * x[8];
    return {mid, cost, left, middle, right};
}

Values rebalance(const Values& x) {
    require(x.size() == 4 && x[1] > 0 && x[2] >= 0 && x[3] >= 0);
    const auto target = x[0], curvature = x[1], buy = x[2], sell = x[3];
    const double up = std::max(curvature * target - buy, 0.0);
    const double down = std::max(-curvature * target - sell, 0.0);
    const double trade = (up - down) / curvature;
    const double cost = buy * std::max(trade, 0.0) + sell * std::max(-trade, 0.0);
    const double gain = (up * up + down * down) / (2 * curvature);
    const double remaining = trade - target;
    return {trade, cost, curvature / 2 * remaining * remaining + cost, gain};
}

Values spread(const Values& x) {
    require(x.size() == 6 && (x[0] == 1 || x[0] == -1) && x[5] > 0);
    const double side = x[0], price = x[1], arrival = x[2], fill = x[3], later = x[4];
    const double realized = 2 * side * (price - later);
    const double movement = 2 * side * (later - fill);
    const double waiting = 2 * side * (fill - arrival);
    const double effective = realized + movement + waiting;
    return {effective, realized, movement, waiting, side * (price - arrival) * x[5]};
}

Values vintage(const Values& x) {
    require(x.size() >= 5 && (x.size() - 2) % 3 == 0);
    double initial = x[1], later = x[1], total = 0;
    Values output(4);
    for (std::size_t i = 2; i < x.size(); i += 3) {
        initial += x[i] * x[i + 1];
        later += x[i] * x[i + 2];
        const double contribution = x[i] * (x[i + 2] - x[i + 1]);
        total += contribution;
        output.push_back(contribution);
    }
    output[0] = initial;
    output[1] = later;
    output[2] = total;
    output[3] = int(later > x[0]) - int(initial > x[0]);
    return output;
}

Values block_test(const Values& x) {
    require(!x.empty() && x.size() <= 20);
    std::vector<std::int64_t> totals;
    std::int64_t sum = 0;
    for (double value : x) {
        require(std::abs(value) <= 1e9 && std::trunc(value) == value);
        const auto integer = static_cast<std::int64_t>(value);
        totals.push_back(integer);
        sum += integer;
    }
    const auto observed = std::abs(sum);
    const std::uint64_t count = std::uint64_t{1} << totals.size();
    std::uint64_t tail = 0;
    for (std::uint64_t mask = 0; mask < count; ++mask) {
        auto signed_sum = sum;
        for (std::size_t i = 0; i < totals.size(); ++i)
            if ((mask >> i) & 1) signed_sum -= 2 * totals[i];
        if (std::abs(signed_sum) >= observed) ++tail;
    }
    return {double(observed), double(tail), double(count), double(tail) / double(count)};
}

Values interaction(const Values& x) {
    require(x.size() >= 6 && x.size() % 3 == 0 && x[0] > 0 && x[1] >= 0 && x[2] >= 0);
    const double curvature = x[0], buy = x[1], sell = x[2];
    Values totals;
    for (int version : {0, 1}) {
        for (bool use_band : {false, true}) {
            double position = 0, net = 0;
            for (std::size_t i = 3; i < x.size(); i += 3) {
                const double target = x[i + version];
                const double lower = target - buy / curvature;
                const double upper = target + sell / curvature;
                const double next = use_band ? std::clamp(position, lower, upper) : target;
                const double trade = next - position;
                net += next * x[i + 2] - buy * std::max(trade, 0.0) - sell * std::max(-trade, 0.0);
                position = next;
            }
            totals.push_back(net);
        }
    }
    totals.push_back((totals[3] - totals[2]) - (totals[1] - totals[0]));
    return totals;
}

Values evaluate(const std::string& method, const Values& x) {
    if (method == "covariance") return covariance(x);
    if (method == "brier") return brier(x);
    if (method == "butterfly") return butterfly(x);
    if (method == "rebalance") return rebalance(x);
    if (method == "spread") return spread(x);
    if (method == "vintage") return vintage(x);
    if (method == "block") return block_test(x);
    if (method == "interaction") return interaction(x);
    throw std::invalid_argument("Unknown method");
}

int main() {
    try {
        std::string line;
        while (std::getline(std::cin, line)) {
            std::istringstream input(line);
            std::string method;
            if (!(input >> method)) continue;
            Values x;
            std::string token;
            while (input >> token) {
                std::size_t end;
                const double value = std::stod(token, &end);
                require(end == token.size() && std::isfinite(value));
                x.push_back(value);
            }
            const auto output = evaluate(method, x);
            std::cout << method << std::setprecision(17);
            for (double result : output) std::cout << ',' << result;
            std::cout << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
