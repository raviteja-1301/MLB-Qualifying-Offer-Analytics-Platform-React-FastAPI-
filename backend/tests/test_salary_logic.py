from backend.app.salary_logic import (
    compute_histogram,
    compute_qualifying_offer,
    parse_salary,
    parse_salary_html,
)


def test_parse_salary_strips_non_digits() -> None:
    assert parse_salary("$12,345,678") == 12345678
    assert parse_salary("  9000000 ") == 9000000
    assert parse_salary("N/A") is None
    assert parse_salary("") is None
    assert parse_salary(None) is None


def test_parse_salary_html_extracts_rows_and_counts_invalid() -> None:
    html = """
    <html><body>
      <table id="salaries-table">
        <tbody>
          <tr>
            <td class="player-name">Player One</td>
            <td class="player-salary">$10,000,000</td>
            <td class="player-year">2024</td>
            <td class="player-level">MLB</td>
          </tr>
          <tr>
            <td class="player-name">Player Two</td>
            <td class="player-salary">N/A</td>
            <td class="player-year">2024</td>
            <td class="player-level">MLB</td>
          </tr>
          <tr>
            <td class="player-name">Player Three</td>
            <td class="player-salary">$5,000,000</td>
            <td class="player-year">2024</td>
            <td class="player-level">MLB</td>
          </tr>
        </tbody>
      </table>
    </body></html>
    """
    parsed = parse_salary_html(html)
    assert parsed.invalid_count == 1
    assert len(parsed.entries) == 2
    assert parsed.entries[0].name == "Player One"
    assert parsed.entries[0].salary == 10_000_000
    assert parsed.entries[1].name == "Player Three"
    assert parsed.entries[1].salary == 5_000_000


def test_compute_qualifying_offer_averages_top_n() -> None:
    parsed = parse_salary_html(
        """
        <table id="salaries-table"><tbody>
          <tr><td class="player-name">A</td><td class="player-salary">$3</td></tr>
          <tr><td class="player-name">B</td><td class="player-salary">$2</td></tr>
          <tr><td class="player-name">C</td><td class="player-salary">$1</td></tr>
        </tbody></table>
        """
    )
    offer, sample = compute_qualifying_offer(parsed.entries, top_n=2)
    assert sample == 2
    assert offer == 2.5


def test_compute_histogram_counts_all_values() -> None:
    histogram = compute_histogram([1, 2, 3, 4], bin_count=2)
    assert histogram is not None
    assert histogram.bin_count == 2
    assert sum(b.count for b in histogram.bins) == 4
