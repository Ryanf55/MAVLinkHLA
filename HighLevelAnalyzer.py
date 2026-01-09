# High Level Analyzer
# For more information and documentation, please go to https://support.saleae.com/extensions/high-level-analyzer-extensions

from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame, StringSetting

# Workaround for Saleae unable to import python packages.
# https://discuss.saleae.com/t/third-party-libraries-with-hlas/595/2
import sys
import site

user_site = site.getusersitepackages()
if user_site not in sys.path:
    sys.path.append(user_site)

from pymavlink import mavutil

class Hla(HighLevelAnalyzer):
    """
    Generic MAVLink analyzer using pymavlink.
    """

    result_types = {
        'mavlink_summary': {
            'format': (
                '{{data.msg_type}} '
                '(id={{data.msg_id}} sys={{data.sysid}} comp={{data.compid}})'
            )
        }
    }

    def __init__(self):
        print("MAVLink HLA initialized")

        # MAVLink parser (v1 + v2)
        self.mav = mavutil.mavlink.MAVLink(None)

        # Track packet timing
        self.packet_start_time = None
        self.packet_end_time = None

    def decode(self, frame: AnalyzerFrame):
        data = frame.data.get('data')
        if not data:
            return None

        byte = data[0]

        if self.packet_start_time is None:
            self.packet_start_time = frame.start_time
        self.packet_end_time = frame.end_time

        try:
            msg = self.mav.parse_char(bytes([byte]))
        except Exception as e:
            print(f"MAVLink parse error: {e}")
            self.packet_start_time = None
            self.packet_end_time = None
            return None

        # No complete message yet
        if msg is None:
            return None

        start_time = self.packet_start_time
        end_time = self.packet_end_time

        # Reset timing for next packet
        self.packet_start_time = None
        self.packet_end_time = None

        details_lines = []
        msg_dict = msg.to_dict()

        # The mavpackettype is duplicate information with the msg_type field in the table, so remove it.
        msg_dict.pop('mavpackettype', None)

        # This block converts the integer representation of enums to their human readable string.
        # IE for BATTERY_STATUS message, the battery_function field now displays "1 (MAV_BATTERY_FUNCTION_ALL)".
        for fieldname in msg.get_fieldnames():
            enum_name = msg.fieldenums_by_name[fieldname] if fieldname in msg.fieldenums_by_name else None
            if enum_name is not None:
                try:
                    value = msg_dict[fieldname]
                    enum_value = mavutil.mavlink.enums[enum_name][value].name
                    value = "%s (%s)" % (value, enum_value)
                    assert fieldname in msg_dict
                    msg_dict[fieldname] = value
                except KeyError as e:
                    value = "%s (%s)" % (value, "[UNKNOWN]")

        for field, value in msg_dict.items():
            display_value = value
            details_lines.append(f"{field}: {display_value}")

        frame = AnalyzerFrame(
            'mavlink_summary',
            start_time,
            end_time,
            {
                'msg_type': msg.get_type(),
                'msg_id': str(msg.get_msgId()),
                'sysid': str(msg.get_srcSystem()),
                'compid': str(msg.get_srcComponent()),
                'details': " ".join(details_lines)
            }
        )

        return [frame]
