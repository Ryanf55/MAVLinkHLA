
  # MAVLink
  
## Background

[MAVLink](https://mavlink.io/en/) is a common protocol used in the robotics for controlling drones planes, copters, rovers, boats, submarines, and other vehicles.

## Demo

Once the extension is installed, you can use the MAVLink analyzer on any async serial stream.
The packet name, sysid and compid will display on the timeline.

![Capture Example](./capture_sample.png)

For detailed packet contents, check the table, which includes all fields.
Enums are conveniently parsed for their human readable representations.

![Table Example](./table_sample.png)

## Dependencies

This extension uses [pymavlink](https://mavlink.io/en/mavgen_python/) to parse the messages.
Any message in upstream MAVLink dialects is supported.

Pymavlink must be installed in the user's site packages to be recognized by Saleae.
This method of supporting dependencies is experimental.

## Contributions

Any contributions are welcome.
