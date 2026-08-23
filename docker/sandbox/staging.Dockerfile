FROM busybox:1.37.0-musl@sha256:222ad6d973c0d198014546a65cd02c5fdedcc172123c5b4c2bf0af636550bd94

COPY docker/sandbox/stage.sh /opt/secmind-stage
RUN chmod 0555 /opt/secmind-stage

ENTRYPOINT ["/opt/secmind-stage"]
