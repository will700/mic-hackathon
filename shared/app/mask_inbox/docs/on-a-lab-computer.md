# On a lab computer

Let the tool run all the time on one computer, for example next to the microscope, and open its page from your own desk. It is for one person at a time.

You need a Linux computer with [Docker](https://docs.docker.com/engine/install/). Images, results, decisions and settings are in a folder of that computer, not in the container. So only that folder needs a [backup](on-a-lab-computer.md#backup).

## Start it

Get the code:

```sh
git clone https://github.com/will700/mic-hackathon.git
cd mic-hackathon/shared/app/server
```

Make the settings, and the folder for images and results:

```sh
cp example.env .env
mkdir data
```

Say in `.env` what is in your images, and what the numbers in your masks mean if they are not [ours](your-folder.md#class-numbers). If `id -u` does not print 1000, set `MASKCHECK_USER` too. Then:

```sh
docker compose up -d
```

The first time takes a few minutes. From then on the tool also starts with the computer. Its page is at `http://localhost:8321`, on that computer.

**Something wrong?** `docker compose logs` says what. `docker compose ps` shows `healthy` when the tool is well.

## Open the page from your desk

The page has no password, so only the lab computer can open it. Go through SSH, with your name and the name of that computer:

```sh
ssh -N -L 8321:localhost:8321 you@lab-computer
```

Leave it running, and open `http://localhost:8321`. Ctrl-C stops it.

> Never publish the port of the page. Everyone who reaches it can see your images and decide about them.

## Give it images

Save them in `data/images` and `data/masks`, as in [Your folder](your-folder.md#the-files). The tool finds them by itself.

Or let your software [send them](sending-images.md), to `http://localhost:8321/cases`. For other computers, set `MASKCHECK_PASSWORD` in `.env` and type `docker compose up -d` again. Their address is `http://lab-computer:8400/cases`, [with the password](sending-images.md#from-another-computer).

To be told each decision, set `MASKCHECK_NOTIFY` to [your own address](receiving-decisions.md), or set it on the page "Connect your lab". For a program on the lab computer itself, the address starts with `http://host.docker.internal`, and the program must listen on `0.0.0.0`.

**One or two masks for each image?** The tool fetches a [model file](your-folder.md#one-or-two-masks) once, into `data/.cache`.

## Backup

Everything is in `data`. Stop the tool, copy it, and start again:

```sh
docker compose stop
tar czf backup.tgz data .env
docker compose start
```

To go back, or to move to another computer:

```sh
docker compose down
mv data data-before
tar xzf backup.tgz
docker compose up -d
```

Keep `data` on a disk of the computer. On some network drives the tool cannot know whether a file is really saved.

## A new version

Make a backup first.

```sh
git pull
docker compose up -d --build
```

If the judge has changed, every image is judged again. Your decisions stay.

## Without Docker

Put [uv](https://docs.astral.sh/uv/getting-started/installation/) in `/usr/local/bin`, and the code in `/opt/mic-hackathon`. Copy the settings, and say in `/etc/maskcheck.env` what is in your images:

```sh
sudo cp /opt/mic-hackathon/shared/app/server/example.env /etc/maskcheck.env
sudo chmod 600 /etc/maskcheck.env
```

Then start it as a service, with images and results in `/srv/maskcheck/data`:

```sh
sudo useradd --system --create-home --home-dir /srv/maskcheck maskcheck
sudo cp /opt/mic-hackathon/shared/app/server/maskcheck.service /etc/systemd/system/
sudo systemctl enable --now maskcheck
```

`journalctl -u maskcheck` shows its messages. When it is well, `curl http://localhost:8321/healthz` answers `{"ok":true}`. `MASKCHECK_DATA`, `MASKCHECK_USER` and `MASKCHECK_MEMORY` are only for Docker.

## Settings

Every option can come from the environment: `--no-browser` is `MASKCHECK_NO_BROWSER=1`. An option that you type wins. All of them: `maskcheck serve --help`.
