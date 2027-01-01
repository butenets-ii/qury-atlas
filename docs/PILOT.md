# Private Linux pilot · закрытый пилот

**EN** · Operator template for systemd 255, Python 3.11+ and one synthetic workspace. Start only after approval for an unused dedicated HTTPS hostname on a private network, a trusted same-host reverse proxy, access controls and an independent service. No changes to other virtual hosts, listeners, system accounts, DNS or VPN are automated here. Keep the existing local installation separate.

**RU** · Нужны отдельное свободное имя HTTPS с доверенным сертификатом, закрытый доступ владельца через локальный обратный прокси и права оператора служб. Без этих условий остановитесь на проверке файлов. Для пилота используйте только синтетические данные. Шаблон не меняет DNS, VPN или настройки других приложений.

## 1 · Preflight / проверка до установки

Run from the verified release root. Check the SHA-256 of the downloaded release independently. Use an unprivileged terminal for inspection. The example assumes the release ZIP with the manifest.

```sh
sha256sum -c SHA256SUMS.txt
python3 --version
systemd-analyze verify "$PWD/deploy/qury-atlas-pilot.service"
sh -n deploy/pilot-admin.sh
ss -ltn 'sport = :18861'
getent passwd qury-atlas-pilot
getent group qury-atlas-pilot
systemctl list-unit-files qury-atlas-pilot.service
```

Stop if the port, service, account, group or any of the four destinations below is taken. Server isolation depends on the host enforcing systemd sandboxing, cgroup limits and network filters. Review the unit before installing. Do not proceed if required features are unavailable. Use a separate, access-controlled HTTPS proxy hostname on port 443, with no path prefix or forwarded identity headers. Never use a shared application origin or public tunnel.

## 2 · Operator-only installation / только для оператора

Replace the reserved example hostname with the approved DNS name. Use a trusted release directory. The following block refuses populated destinations. The application never needs root.

```sh
(
  set -eu
  host=atlas.example.invalid
  test "$host" != atlas.example.invalid
  for d in /opt/qury-atlas-pilot /etc/qury-atlas-pilot /var/lib/qury-atlas-pilot /etc/systemd/system/qury-atlas-pilot.service
  do
    sudo test ! -e "$d" && sudo test ! -L "$d" || exit 1
  done
  test -z "$(ss -Hltn 'sport = :18861')"
  if getent passwd qury-atlas-pilot || getent group qury-atlas-pilot; then exit 1; fi
  sudo install -d -m 0755 /opt/qury-atlas-pilot/web
  sudo install -m 0644 atlas.py storage.py handoff.py execution.py adapters.py /opt/qury-atlas-pilot/
  sudo install -m 0644 web/app.css web/app.js web/mark.svg web/index.html /opt/qury-atlas-pilot/web/
  sudo install -d -m 0700 /etc/qury-atlas-pilot
  sudo install -m 0700 deploy/pilot-admin.sh /etc/qury-atlas-pilot/
  printf 'ATLAS_ORIGIN=https://%s\n' "$host" | sudo install -m 0600 /dev/stdin /etc/qury-atlas-pilot/runtime.env
  sudo install -m 0644 deploy/qury-atlas-pilot.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl start qury-atlas-pilot.service
)
```

The dedicated DynamicUser and private StateDirectory isolate the pilot. Data stays in `/var/lib/qury-atlas-pilot`. Initial launch requires an empty directory. A marker records the exact origin and prevents local-mode reuse. The service accepts HTTP only on `127.0.0.1:18861` behind the private proxy. It denies outbound connect calls and rejects model test and execution operations. The unit caps memory at 256 MiB, CPU at 50% of one core and tasks at 64. Check free space separately. No disk quota is installed.

## 3 · Acceptance / приёмка

```sh
systemctl is-active qury-atlas-pilot.service
systemctl show qury-atlas-pilot.service -p User -p DynamicUser -p MemoryMax -p TasksMax
ss -ltn 'sport = :18861'
curl --fail --silent http://127.0.0.1:18861/healthz
sudo /etc/qury-atlas-pilot/pilot-admin.sh issue
```

Run the last command in a private terminal only. The helper uses the same dynamic user and state directory. Do not store the one-use URL in shell history, screenshots, logs or reports. The proxy must preserve the exact Host and Origin, terminate private TLS, enforce owner access, cap the request body at 1,450,000 bytes and limit request rates and timeouts. Keep client cookies and request bodies out of logs. Check the login page and the authenticated **Server · pilot** label, disabled execution, denied access from an unauthorized device and a task surviving a service restart. A successful health probe alone cannot establish identity.

После входа проверьте метку «Сервер · пилот», отсутствие внешних запусков, доступ только разрешённых устройств и восстановление учебной карточки после перезапуска. Автозапуск включайте только после приёмки командой `sudo systemctl enable qury-atlas-pilot.service`.

## 4 · Backup and rollback / резерв и откат

Use `sudo /etc/qury-atlas-pilot/pilot-admin.sh backup before-update-01` with a unique label. The helper creates `backup-before-update-01.sqlite3` in the service state directory. Copy it out with operator rights to a protected separate location, verify its digest and rehearse [restore](BACKUP-RESTORE.md) offline into a fresh path. Keep the origin marker with the matching pilot snapshot, out of source control. Do not restore authentication sessions or provider configuration.

For rollback stop and disable **only** this unit using `sudo systemctl disable --now qury-atlas-pilot.service`. Revoke only its dedicated proxy mapping. Retain code, state and backup until verified. To reverse an update, restore the matching previous release and its separate pre-update storage snapshot, including the original marker, under the same systemd-managed identity. Never reuse the dynamic numeric UID outside systemd. Never point an older binary at working data.

Для отката остановите только пилот. Отключите только его выделенное правило доступа. Оставьте обе копии до проверки. Возврат версии выполняйте с резервом соответствующего выпуска и маркером прежнего адреса. Не переносите сеансы, приватные настройки, учётные данные или данные других проектов.
