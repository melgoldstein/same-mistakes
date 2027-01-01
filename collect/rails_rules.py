"""Did pluralize start with the rules of Ruby on Rails? Reads both rule lists from GitHub and prints the equal rules.

Our test tied these two programs, although their documents name no common source. This looks into the code: the rule list
of Rails 3.2.13 (March 2013) and the first commit of pluralize (1 April 2013). Both are under the MIT licence.
"""
import re
import urllib.request

RAILS = "https://raw.githubusercontent.com/rails/rails/v3.2.13/activesupport/lib/active_support/inflections.rb"
PLURALIZE = "https://raw.githubusercontent.com/plurals/pluralize/eedf5076a6d55ef3fbac5e72d71826a0385a936d/index.js"


def rules(url, call):
    """All rules in their order: (plural or singular, pattern, replacement), with $1 for the first group."""
    text = urllib.request.urlopen(url, timeout=60).read().decode("utf8")
    return [(kind.lower(), pattern, re.sub(r"\\(\d)", r"$\1", new)) for kind, pattern, new in re.findall(call, text)]


def main():
    rails = rules(RAILS, r"inflect\.(plural|singular)\((/.+?/i?), '(.*?)'\)")
    other = rules(PLURALIZE, r"pluralize\.add(Plural|Singular)Rule\((/.+?/i?), '(.*?)'\)")
    equal = [r for r in other if r in rails]
    print(f"Rails 3.2.13: {len(rails)} rules. First commit of pluralize: {len(other)} rules. Letter for letter the same: {len(equal)}")
    print("In the same order:", equal == [r for r in rails if r in other])
    for rule in equal:
        print("  ", *rule)


if __name__ == "__main__":
    main()
