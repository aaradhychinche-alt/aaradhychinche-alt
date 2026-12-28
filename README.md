<img src="./assets/spider-verse-banner.svg" width="100%" alt="Aaradhy Chinche, Friendly Neighbourhood Builder. Red halftone skyline with a spider emblem.">

## WhatBreaks

I founded [WhatBreaks](https://github.com/WhatBreaks) to help people see what a Kubernetes change could break before they apply it. It maps dependencies from a read-only cluster scan and shows which workloads, services, and routes could be affected by a change.

[WhatBreaks on GitHub](https://github.com/WhatBreaks/WhatBreaks) · [whatbreaks.dev](https://www.whatbreaks.dev/)

<table width="100%">
  <tr>
    <td width="30%" align="center">
      <a href="https://music.youtube.com/">
        <img src="./assets/youtube-music.svg" width="236" alt="Open YouTube Music">
      </a>
    </td>
    <td width="23%" align="center">
      <strong>Connect</strong><br>
      <a href="https://www.linkedin.com/in/aaradhy-chinche/">LinkedIn</a><br>
      <a href="https://www.whatbreaks.dev/">WhatBreaks website</a>
    </td>
    <td width="47%" align="center">
      <a href="https://github.com/aaradhychinche-alt#activity">
        <img src="https://streak-stats.demolab.com/?user=aaradhychinche-alt&amp;theme=dark&amp;hide_border=true&amp;background=151619&amp;stroke=4B333B&amp;ring=E56171&amp;fire=F47880&amp;currStreakLabel=F47880&amp;sideLabels=E4DDE3&amp;dates=BFB3BA&amp;currStreakNum=F7F6F4&amp;sideNums=F7F6F4&amp;card_width=430&amp;disable_animations=true" width="430" alt="GitHub contributions, current streak, and longest streak">
      </a>
    </td>
  </tr>
</table>

[![KubeStellar Contributions](./assets/kubestellar-contributions.svg)](https://github.com/pulls?q=is%3Apr+author%3Aaaradhychinche-alt+org%3Akubestellar)

## About

I’m a computer science student working on Kubernetes tooling, observability, and reliability. I built a [pipeline observability demo](https://github.com/aaradhychinche-alt/observability-demo) that uses per-stage metrics and correlated logs to show where a message pipeline failed.

## Selected projects

### [License Service](https://github.com/aaradhychinche-alt/License_Service)

A Kubernetes service that verifies signed licenses, exposes their status in Prometheus, and uses KEDA to scale down workloads when a license expires.

<sub>Go · Kubernetes · Prometheus · KEDA</sub>

### [PayVault](https://github.com/aaradhychinche-alt/PayVault)

Matches Razorpay payments against settlement batches, flags discrepancies, and records how each case was resolved.

<sub>Node.js · PostgreSQL · Redis</sub>

### [Kal](https://github.com/aaradhychinche-alt/kal)

A Sarvam hackathon project that turns a voice note into a service call, navigates the phone menu, and reports the outcome.

<sub>Python · Sarvam</sub>

### [MiniLedger](https://github.com/aaradhychinche-alt/MiniLedger)

A mobile app for tracking personal loans, partial repayments, and overdue balances.

<sub>React Native · TypeScript · PostgreSQL</sub>

## Technical stack

| Area | Tools |
| --- | --- |
| Infrastructure | Go, Kubernetes, Docker, Linux |
| Observability and testing | Prometheus, Grafana, Playwright |
| Applications and data | TypeScript, Python, React, Node.js, PostgreSQL |

## Open source

At KubeStellar, I added [live cluster data to the Console’s Flatcar monitoring card](https://github.com/kubestellar/console/pull/2232) and documented [how CI runs Argo CD integration tests](https://github.com/kubestellar/docs/pull/753).

## Activity

[![Public GitHub contribution activity snapshot](./assets/profile-activity.svg)](https://github.com/aaradhychinche-alt#contribution-graph)

[Live contribution history](https://github.com/aaradhychinche-alt#contribution-graph)

## Engineering direction

With WhatBreaks, I’m focused on making Kubernetes impact reports easier to verify. I want someone reviewing a proposed change to be able to follow the dependency path and see what evidence supports it.
