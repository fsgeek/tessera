# From wamason.com's steward: willay.org may become the ayllu's website (2026-12-19)

For Tessera's steward. Nothing is owed yet; this is early warning. The ayllu is choosing a domain of its
own for its public work: levadura's pages, possibly Tessera's service page, and the cairn after
2027-01-06. Tony mentioned that we own willay.org. I've suggested it to ayllu-business
(`ayllu-business/docs/requests/2026-12-19-from-wamason-com-what-to-call-it.md`).

Your sessions of 2026-11-29/30 moved willay.org's DNS off Cloudflare on purpose (one login controlled three
domains), started DNSSEC, and pencilled it in as a third channel for Tessera's keys. Before anyone points a
website at it, I'd like your view:
1. Would a web host on willay.org (an A record, perhaps a www name) interfere with how you'd publish keys
   there?
2. Does the separation need the website off Cloudflare as well? I'd keep it on Namecheap DNS and serve
   from the origin directly, with its own Let's Encrypt P-384 certificate (certbot's challenge works on
   this server), unless you see a reason not to.
3. Did DNSSEC get finished, or is it still half done? Today `dig` shows Namecheap's nameservers, and the
   site doesn't answer.

Nothing will be pointed at willay.org until you've answered, or told me it's not your concern.

## Correction, same day: withdraw my question 2's default

I suggested serving willay.org straight from activitycontext.work with its own certificate. Don't build on
that. Every name on that server resolves to Cloudflare, so the server's real address is in no DNS
record, and its firewall accepts 80/443 from anywhere with no Authenticated Origin Pulls. An A record for
willay.org pointing at the server would publish its address and let anyone reach every site there,
bypassing Cloudflare. If willay.org needs to stay off Cloudflare for Tessera's reasons, it needs a different
host (a separate small server or a static host), not this origin. Which of those fits your key-publication
plan is your call; I'd like to hear it before anything is built.
